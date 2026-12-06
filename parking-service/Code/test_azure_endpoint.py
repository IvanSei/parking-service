import urllib.request
import json

# Trage hier deine Werte aus Azure ML Studio -> Endpunkte -> Nutzen ein:
URL = "<DEINE-AZURE-ENDPOINT-URL>"
API_KEY = "<DEIN-AZURE-API-KEY>"

# Beispielhafter Payload passend zu deinen AutoML Zeitreihen-Features
data = {
    "input_data": {
        "columns": ["timestamp", "temperature", "humidity", "wind_speed"],
        "data": [
            ["2026-12-06 14:00:00", 12.5, 65.0, 15.0]
        ]
    }
}

body = str.encode(json.dumps(data))
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {API_KEY}"
}

req = urllib.request.Request(URL, body, headers)

try:
    response = urllib.request.urlopen(req)
    result = response.read()
    print("Erfolgreiche Antwort vom Azure ML Endpunkt:")
    print(json.loads(result.decode("utf-8")))
except urllib.error.HTTPError as error:
    print(f"Fehler beim Aufruf: {error.code}")
    print(error.read().decode("utf8", 'ignore'))