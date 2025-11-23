"""
Quick script to start a WAHA session and get the QR code.
Run this to connect your WhatsApp without using the dashboard.
"""

import requests
import json

# WAHA API endpoint
WAHA_URL = "http://localhost:3001"
API_KEY = "ef90781378f54e41813280432ec174df"

# Headers with authentication
HEADERS = {
    "Content-Type": "application/json",
    "X-Api-Key": API_KEY
}

# 1. Start a new session
print("🚀 Starting WhatsApp session...")
response = requests.post(
    f"{WAHA_URL}/api/sessions/start",
    json={
        "name": "default",
        "config": {
            "proxy": None,
            "noweb": {
                "store": {
                    "enabled": True,
                    "fullSync": False
                }
            }
        }
    },
    headers=HEADERS
)

if response.status_code == 201 or response.status_code == 200:
    print("✅ Session started!")
    data = response.json()
    print(json.dumps(data, indent=2))
else:
    print(f"❌ Error: {response.status_code}")
    print(response.text)
    exit(1)

# 2. Get QR code
print("\n📱 Getting QR code...")
qr_response = requests.get(f"{WAHA_URL}/api/default/auth/qr", headers=HEADERS)

if qr_response.status_code == 200:
    qr_data = qr_response.json()
    print("\n" + "="*50)
    print("QR CODE:")
    print("="*50)
    print(qr_data.get("qr", "No QR code available"))
    print("="*50)
    print("\n📲 Scan this QR code with WhatsApp:")
    print("   WhatsApp → Settings → Linked Devices → Link a Device")
else:
    print(f"❌ Could not get QR code: {qr_response.status_code}")
    print(qr_response.text)

# 3. Set webhook
print("\n🔗 Setting webhook...")
webhook_response = requests.post(
    f"{WAHA_URL}/api/default/settings/webhook",
    json={
        "url": "http://host.docker.internal:8000/webhook/whatsapp",
        "events": ["message"]
    },
    headers=HEADERS
)

if webhook_response.status_code == 200:
    print("✅ Webhook configured!")
else:
    print(f"⚠️ Webhook setup failed: {webhook_response.status_code}")

print("\n✅ All done! Scan the QR code above with your phone.")
