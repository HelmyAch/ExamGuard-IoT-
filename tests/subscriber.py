import os
import sys
from pathlib import Path

import paho.mqtt.client as mqtt

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import (  # noqa: E402
    MQTT_HOST as HOST, MQTT_PORT as PORT, MQTT_ALERT_TOPIC as TOPIC,
    DEVICE_ID, LOCATION, make_mqtt_client,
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


client = make_mqtt_client("examguard-test-subscriber")

client.on_connect = on_connect
client.on_message = on_message

print("Connexion au broker...")
client.connect(HOST, PORT, keepalive=60)
client.loop_forever()