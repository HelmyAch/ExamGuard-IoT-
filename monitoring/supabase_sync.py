"""Copie chaque alerte (ligne + photo) dans Supabase, si .env est rempli."""

import threading
from pathlib import Path

import requests

from config import BASE_DIR, SUPABASE_SECRET_KEY, SUPABASE_URL

ENABLED = bool(SUPABASE_URL and SUPABASE_SECRET_KEY)
_HEADERS = {"apikey": SUPABASE_SECRET_KEY, "Authorization": f"Bearer {SUPABASE_SECRET_KEY}"}


def _upload_photo(capture_path):
    path = Path(capture_path)
    if not path.is_absolute():
        path = BASE_DIR / path
    if not capture_path or not path.is_file():
        return None
    response = requests.post(
        f"{SUPABASE_URL}/storage/v1/object/captures/{path.name}",
        headers={**_HEADERS, "Content-Type": "image/jpeg", "x-upsert": "true"},
        data=path.read_bytes(),
        timeout=20,
    )
    response.raise_for_status()
    return path.name


def _send(data):
    try:
        photo = _upload_photo(str(data.get("capture_path", "")))
        response = requests.post(
            f"{SUPABASE_URL}/rest/v1/alerts",
            headers={**_HEADERS, "Prefer": "return=minimal"},
            json={
                "device_id": str(data["device_id"]),
                "object_name": str(data["object"]),
                "confidence": float(data["confidence"]),
                "location": str(data.get("location", "salle_examen")),
                "photo": photo,
                "detected_at": str(data["timestamp"]),
            },
            timeout=20,
        )
        response.raise_for_status()
        print("Supabase   : enregistré", data.get("object"))
    except Exception as error:  # le local continue même si Internet tombe
        detail = getattr(getattr(error, "response", None), "text", "")
        print("Erreur Supabase :", error, detail[:200])


def send_alert(data):
    if ENABLED:
        threading.Thread(target=_send, args=(data,), daemon=True).start()
