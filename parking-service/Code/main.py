from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional

# ---------------------------------------------------------------------------
# Business-Logik: Vorhersage freier Parkplätze
# ---------------------------------------------------------------------------
def predict_parking_spots(stunde: int, wochentag: str, gesamtkapazitaet: int, ist_wochenende: bool) -> tuple[int, float, str]:
    """
    Berechnet basierend auf Tageszeit, Wochentag und Gesamtkapazität 
    eine prognostizierte Auslastung und die Anzahl freier Plätze.
    """
    # Basis-Auslastungsfaktor nach Tageszeit
    if 0 <= stunde < 6:
        base_factor = 0.15  # Nachts: fast leer
    elif 6 <= stunde < 9:
        base_factor = 0.65  # Morgen-Rushhour
    elif 9 <= stunde < 16:
        base_factor = 0.85  # Hauptgeschäftszeit: hohe Auslastung
    elif 16 <= stunde < 19:
        base_factor = 0.70  # Feierabendverkehr
    else:
        base_factor = 0.35  # Später Abend: mässige Belegung

    # Wochenend-Korrektur
    if ist_wochenende or wochentag.lower() in ["samstag", "sonntag", "saturday", "sunday"]:
        base_factor = max(0.20, base_factor * 0.75)

    auslastung_prozent = round(base_factor * 100, 1)
    belegte_plaetze = int(gesamtkapazitaet * base_factor)
    freie_plaetze = max(0, gesamtkapazitaet - belegte_plaetze)

    # Ampel-Status
    if auslastung_prozent >= 85.0:
        status = "Rot (Sehr hohe Auslastung)"
    elif auslastung_prozent >= 60.0:
        status = "Gelb (Mittlere Auslastung)"
    else:
        status = "Grün (Viele freie Plätze)"

    return freie_plaetze, auslastung_prozent, status


# ---------------------------------------------------------------------------
# Pydantic Schemas (Input & Output Validierung)
# ---------------------------------------------------------------------------
class ParkingPredictionRequest(BaseModel):
    stunde: int = Field(..., ge=0, le=23, description="Uhrzeit / Stunde des Tages (0 bis 23)", example=14)
    wochentag: str = Field(default="Montag", description="Wochentag (z. B. Montag, Samstag)", example="Dienstag")
    gesamtkapazitaet: int = Field(default=250, gt=0, description="Gesamtzahl der Parkplätze", example=300)
    ist_wochenende: Optional[bool] = Field(default=False, description="Ist es ein Feiertag oder Wochenende?")


class ParkingPredictionResponse(BaseModel):
    stunde: int
    wochentag: str
    gesamtkapazitaet: int
    prognostizierte_freie_plaetze: int
    auslastung_prozent: float
    status: str
    hinweis: str


# ---------------------------------------------------------------------------
# FastAPI App & Endpoint-Definition
# ---------------------------------------------------------------------------
app = FastAPI(
    title="ParkingPredictionAPI",
    description="Microservice zur Prognose freier Parkplätze basierend auf Tageszeit und Wochentag.",
    version="1.0.0"
)

@app.post("/predict-parking", response_model=ParkingPredictionResponse, summary="Parkplatz-Auslastung vorhersagen")
async def predict_parking(req: ParkingPredictionRequest):
    """
    Nimmt Daten zur Parksituation entgegen und liefert die prognostizierten freien Plätze zurück.
    """
    freie_plaetze, auslastung, status = predict_parking_spots(
        stunde=req.stunde,
        wochentag=req.wochentag,
        gesamtkapazitaet=req.gesamtkapazitaet,
        ist_wochenende=req.ist_wochenende or False
    )

    hinweis = (
        f"Zu Stunde {req.stunde}:00 Uhr werden voraussichtlich {freie_plaetze} von "
        f"{req.gesamtkapazitaet} Plätzen frei sein."
    )

    return ParkingPredictionResponse(
        stunde=req.stunde,
        wochentag=req.wochentag,
        gesamtkapazitaet=req.gesamtkapazitaet,
        prognostizierte_freie_plaetze=freie_plaetze,
        auslastung_prozent=auslastung,
        status=status,
        hinweis=hinweis
    )