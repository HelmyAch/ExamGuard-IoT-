"""
Configuration commune ExamGuard IoT.

Toutes les valeurs viennent du fichier .env (copie de .env.example).
Les chemins sont absolus : les scripts marchent quel que soit le dossier
depuis lequel on les lance.
"""

import os
import ssl
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _bool(name, default="false"):
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "oui"}


# ---------- MQTT ----------
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TLS = _bool("MQTT_TLS")
MQTT_USERNAME = os.getenv("MQTT_USERNAME", "")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD", "")

TOPIC_PREFIX = os.getenv("MQTT_TOPIC_PREFIX", "mp2l/helmi/examguard")
MQTT_ALERT_TOPIC = f"{TOPIC_PREFIX}/alert"
MQTT_STATUS_TOPIC = f"{TOPIC_PREFIX}/status"

DEVICE_ID = os.getenv("DEVICE_ID", "pc-helmi")
LOCATION = os.getenv("LOCATION", "salle_examen")

# ---------- IA ----------
_custom_model = BASE_DIR / "models" / "examguard_best.pt"
MODEL_PATH = os.getenv("MODEL_PATH") or (
    str(_custom_model) if _custom_model.exists() else "yolo11n.pt"
)
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.35"))
ALERT_DELAY = float(os.getenv("ALERT_DELAY", "5"))
# Noms de classes du modèle qui déclenchent une alerte (séparés par des virgules)
FORBIDDEN_OBJECTS = {
    name.strip()
    for name in os.getenv("FORBIDDEN_OBJECTS", "cell phone,laptop,book,backpack").split(",")
    if name.strip()
}

# ---------- Stockage ----------
DATABASE_PATH = BASE_DIR / "database" / "examguard.db"
CAPTURES_DIRECTORY = BASE_DIR / "captures" / "examguard"


# ---------- Supabase (facultatif) ----------
SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_SECRET_KEY = os.getenv("SUPABASE_SECRET_KEY", "").strip()


def make_mqtt_client(client_id):
    """Crée un client paho-mqtt configuré (TLS + identifiants si besoin)."""
    import paho.mqtt.client as mqtt

    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"{client_id}-{os.getpid()}",
    )
    if MQTT_USERNAME:
        client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    if MQTT_TLS:
        client.tls_set(cert_reqs=ssl.CERT_REQUIRED)
    return client
