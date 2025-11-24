import requests
import json

WAHA_URL = "http://localhost:3001"
API_KEY = "ef90781378f54e41813280432ec174df"

headers = {
    "X-Api-Key": API_KEY
}

try:
    response = requests.get(f"{WAHA_URL}/api/sessions/default", headers=headers)
    print(json.dumps(response.json(), indent=2))
except Exception as e:
    print(e)
