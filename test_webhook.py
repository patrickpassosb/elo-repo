import requests
import json

URL = "http://localhost:8000/webhook/whatsapp"

payload = {
    "event": "message",
    "session": "default",
    "payload": {
        "id": "false_1234567890@c.us_ABC123",
        "timestamp": 1672531200,
        "from": "5511999999999@c.us",
        "to": "5511996143381@c.us",
        "body": "Oi, teste de webhook",
        "hasMedia": False,
        "type": "chat",
        "_data": {
            "notifyName": "Test User"
        }
    }
}

try:
    print(f"Sending webhook to {URL}...")
    response = requests.post(URL, json=payload)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
