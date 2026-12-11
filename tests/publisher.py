import os
import json
from datetime import datetime

import sys
from pathlib import Path

import paho.mqtt.client as mqtt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import (  # noqa: E402
    MQTT_HOST as HOST, MQTT_PORT as PORT, MQTT_ALERT_TOPIC as TOPIC,
    DEVICE_ID, LOCATION, make_mqtt_client,
)

message = {
    "device_id": DEVICE_ID,
    "system": "ExamGuard IoT",
    "event": "unauthorized_object",
    "object": sys.argv[1] if len(sys.argv) > 1 else "cell phone",
    "confidence": 0.82,
    "location": LOCATION,
    "timestamp": datetime.now().isoformat()
}

client = make_mqtt_client("examguard-test-publisher")

print(f"Connexion à {HOST}:{PORT}")

client.connect(HOST, PORT, keepalive=60)
client.loop_start()

result = client.publish(
    TOPIC,
    json.dumps(message),
    qos=1
)

result.wait_for_publish()

if result.rc == mqtt.MQTT_ERR_SUCCESS:
    print("Message publié avec succès")
    print(json.dumps(message, indent=4))
else:
    print("Échec de publication, code :", result.rc)

client.disconnect()
client.loop_stop()