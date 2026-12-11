"""
Dashboard web ExamGuard IoT (Flask).

Lit la base SQLite remplie par subscriber.py et suit le statut du detecteur
via MQTT. Accessible sur http://127.0.0.1:8080 et, depuis un telephone du meme
Wi-Fi, sur http://<IP du PC>:8080.
"""

import json
import socket
import sqlite3
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import (  # noqa: E402
    MQTT_HOST, MQTT_PORT, MQTT_STATUS_TOPIC, DATABASE_PATH,
    CAPTURES_DIRECTORY, FORBIDDEN_OBJECTS, make_mqtt_client,
)

from flask import Flask, jsonify, send_from_directory  # noqa: E402

PORT = 8080
WEB_DIRECTORY = Path(__file__).resolve().parent / "web"

app = Flask(__name__)

_device = {"status": "unknown", "since": None}
_device_lock = threading.Lock()


# ---------- MQTT (statut du detecteur) ----------

def _on_connect(client, userdata, flags, reason_code, properties=None):
    try:
        client.subscribe(MQTT_STATUS_TOPIC, qos=1)
    except Exception:
        pass


def _on_message(client, userdata, message):
    try:
        data = json.loads(message.payload.decode("utf-8"))
        status = data.get("status", "unknown")
        if status not in ("online", "offline"):
            status = "unknown"
        with _device_lock:
            _device["status"] = status
            _device["since"] = data.get("timestamp")
    except Exception:
        pass


def _mqtt_loop():
    """Thread de fond : ne plante jamais si le broker est absent."""
    while True:
        try:
            client = make_mqtt_client("examguard-web")
            client.on_connect = _on_connect
            client.on_message = _on_message
            client.on_disconnect = _on_disconnect
            client.connect(MQTT_HOST, MQTT_PORT, keepalive=30)
            client.loop_forever(retry_first_connection=True)
        except Exception:
            with _device_lock:
                _device["status"] = "unknown"
            time.sleep(3)


def _on_disconnect(*args, **kwargs):
    with _device_lock:
        _device["status"] = "unknown"


# ---------- Base de donnees ----------

def _row_to_dict(row):
    item = dict(row)
    path = item.get("capture_path") or ""
    item["image_url"] = "/captures/" + Path(path).name if path else None
    return item


def _read_database():
    counts = {name: 0 for name in sorted(FORBIDDEN_OBJECTS)}
    if not Path(DATABASE_PATH).exists():
        return 0, counts, None, []
    try:
        connection = sqlite3.connect(f"file:{DATABASE_PATH}?mode=ro", uri=True, timeout=2)
        connection.row_factory = sqlite3.Row
        try:
            total = connection.execute("SELECT COUNT(*) FROM detections").fetchone()[0]
            for row in connection.execute(
                "SELECT object_name, COUNT(*) AS n FROM detections GROUP BY object_name"
            ):
                counts[row["object_name"]] = row["n"]
            rows = connection.execute(
                "SELECT * FROM detections ORDER BY id DESC LIMIT 50"
            ).fetchall()
        finally:
            connection.close()
    except sqlite3.Error:
        return 0, counts, None, []
    history = [_row_to_dict(r) for r in rows]
    return total, counts, (history[0] if history else None), history


# ---------- Routes ----------

@app.route("/")
def index():
    return send_from_directory(WEB_DIRECTORY, "index.html")


@app.route("/api/state")
def api_state():
    total, counts, latest, history = _read_database()
    with _device_lock:
        device = dict(_device)
    response = jsonify(
        device=device, total=total, counts=counts, latest=latest, history=history
    )
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/captures/<path:name>")
def captures(name):
    return send_from_directory(CAPTURES_DIRECTORY, name)


# ---------- Demarrage ----------

def _lan_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))  # UDP : aucun paquet envoye
        return sock.getsockname()[0]
    except OSError:
        return None
    finally:
        sock.close()


if __name__ == "__main__":
    threading.Thread(target=_mqtt_loop, daemon=True).start()
    print(f"Dashboard web : http://127.0.0.1:{PORT}")
    ip = _lan_ip()
    if ip:
        print(f"Depuis un telephone (meme Wi-Fi) : http://{ip}:{PORT}")
    app.run(host="0.0.0.0", port=PORT, threaded=True, use_reloader=False)
