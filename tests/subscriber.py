import os
from dotenv import load_dotenv
import paho.mqtt.client as mqtt

load_dotenv()

HOST = os.getenv("MQTT_HOST", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = os.getenv(
    "MQTT_ALERT_TOPIC",
    "mp2l/helmi/smartguard/alert"
)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("Connexion MQTT réussie")
        print("Broker :", f"{HOST}:{PORT}")
        print("Topic  :", TOPIC)
        print("En attente des messages...")

        client.subscribe(TOPIC, qos=1)
    else:
        print("Connexion MQTT refusée :", reason_code)


def on_message(client, userdata, message):
    payload = message.payload.decode("utf-8")

    print("\n===== MESSAGE MQTT REÇU =====")
    print("Topic   :", message.topic)
    print("QoS     :", message.qos)
    print("Payload :", payload)
    print("=============================")


client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="smartguard-subscriber-helmi"
)

client.on_connect = on_connect
client.on_message = on_message

print("Connexion au broker...")
client.connect(HOST, PORT, keepalive=60)
client.loop_forever()