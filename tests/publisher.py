import os
import json
from datetime import datetime

from dotenv import load_dotenv
import paho.mqtt.client as mqtt

load_dotenv()

HOST = os.getenv("MQTT_HOST", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = os.getenv(
    "MQTT_ALERT_TOPIC",
    "mp2l/helmi/smartguard/alert"
)

message = {
    "device_id": "pc-helmi",
    "event": "forbidden_object",
    "object": "bottle",
    "confidence": 0.82,
    "location": "salle_mp2l",
    "timestamp": datetime.now().isoformat()
}

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="smartguard-publisher-helmi"
)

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