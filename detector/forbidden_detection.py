import argparse
import sys
import cv2
import time
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from pathlib import Path
from datetime import datetime
from ultralytics import YOLO
import paho.mqtt.client as mqtt


# ==========================================
# 1-3. CONFIGURATION (fichier .env, voir config.py)
# ==========================================

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import (  # noqa: E402
    MQTT_HOST, MQTT_PORT, MQTT_ALERT_TOPIC, MQTT_STATUS_TOPIC,
    MODEL_PATH, FORBIDDEN_OBJECTS, CONFIDENCE_THRESHOLD, ALERT_DELAY,
    CAPTURES_DIRECTORY, DEVICE_ID, LOCATION, make_mqtt_client,
)

# Source vidéo : webcam (index), fichier vidéo ou image
parser = argparse.ArgumentParser(description="ExamGuard IoT - détecteur")
parser.add_argument("--camera", type=int, default=0, help="index webcam (défaut 0)")
parser.add_argument("--source", help="image ou vidéo à analyser au lieu de la webcam")
parser.add_argument("--show", action="store_true", help="afficher aussi une fenêtre OpenCV (q pour quitter)")
parser.add_argument("--stream-port", type=int, default=8081, help="port du flux MJPEG (défaut 8081)")
args = parser.parse_args()

# Historique des dernières alertes
last_alert_times = {}

CAPTURES_DIRECTORY.mkdir(parents=True, exist_ok=True)


# ==========================================
# 4. CONNEXION AU BROKER MQTT
# ==========================================

def on_connect(
    client,
    userdata,
    flags,
    reason_code,
    properties
):
    """
    Fonction appelée lorsque le client MQTT
    se connecte au broker HiveMQ.
    """

    if reason_code == 0:

        print("Connexion MQTT réussie")

        # Message indiquant que le système est actif
        status_message = {
            "device_id": DEVICE_ID,
            "system": "ExamGuard IoT",
            "status": "online",
            "timestamp": datetime.now().isoformat()
        }

        # Publication du statut sur MQTT
        client.publish(
            MQTT_STATUS_TOPIC,
            json.dumps(status_message),
            qos=1,
            retain=True
        )

    else:
        print(
            "Erreur de connexion MQTT :",
            reason_code
        )


# ==========================================
# 5. PUBLICATION DES ALERTES MQTT
# ==========================================

def publish_alert(
    client,
    object_name,
    confidence,
    capture_path
):
    """
    Publie une alerte JSON lorsqu'un objet
    non autorisé est détecté.

    Paramètres :
    client       : client MQTT
    object_name  : nom de l'objet détecté
    confidence   : confiance du modèle YOLO
    capture_path : chemin de la capture JPEG
    """

    # Création du message JSON
    message = {
        "device_id": DEVICE_ID,
        "system": "ExamGuard IoT",
        "event": "unauthorized_object",
        "object": object_name,
        "confidence": round(confidence, 2),
        "location": LOCATION,
        "capture_path": capture_path,
        "timestamp": datetime.now().isoformat()
    }

    # Publication vers le broker HiveMQ
    result = client.publish(
        MQTT_ALERT_TOPIC,
        json.dumps(message),
        qos=1
    )

    if result.rc == mqtt.MQTT_ERR_SUCCESS:

        print(
            f"ALERTE MQTT PUBLIÉE : "
            f"{object_name}, "
            f"confiance={confidence:.2f}, "
            f"capture={capture_path}"
        )

    else:

        print(
            "Erreur de publication MQTT :",
            result.rc
        )


# ==========================================
# 6. ENREGISTREMENT DES CAPTURES
# ==========================================

def save_capture(
    frame,
    object_name
):
    """
    Enregistre une image JPEG lorsqu'un
    objet non autorisé est détecté.

    Retourne le chemin du fichier créé.
    """

    # Date unique pour chaque capture
    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    # Remplacement des espaces dans le nom
    safe_object_name = object_name.replace(
        " ",
        "_"
    )

    # Nom du fichier JPEG
    filename = (
        f"{safe_object_name}_{timestamp}.jpg"
    )

    # Chemin complet de la capture
    capture_path = (
        CAPTURES_DIRECTORY / filename
    )

    # Enregistrement de l'image
    success = cv2.imwrite(
        str(capture_path),
        frame
    )

    if success:

        print(
            "Capture enregistrée :",
            capture_path
        )

        return str(capture_path)

    print(
        "ERREUR : impossible d'enregistrer la capture"
    )

    return ""


# ==========================================
# 7. GESTION DES ALERTES REPETITIVES
# ==========================================

def alert_allowed(object_name):
    """
    Autorise une alerte uniquement si
    cinq secondes se sont écoulées depuis
    la dernière alerte de la même classe.
    """

    current_time = time.time()

    last_time = last_alert_times.get(
        object_name,
        0
    )

    if current_time - last_time >= ALERT_DELAY:

        last_alert_times[object_name] = current_time

        return True

    return False


# ==========================================
# 7b. FLUX VIDEO MJPEG (pour le site web)
# ==========================================

_frame_lock = threading.Lock()
_latest_jpeg = None
STREAM_FPS = 15


def publish_frame(frame):
    """Encode la dernière image annotée en JPEG pour le flux web."""
    global _latest_jpeg
    ok, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
    if ok:
        with _frame_lock:
            _latest_jpeg = buffer.tobytes()


class StreamHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path.split("?")[0] != "/stream":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=frame")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        try:
            while True:
                with _frame_lock:
                    jpeg = _latest_jpeg
                if jpeg is not None:
                    self.wfile.write(
                        b"--frame\r\nContent-Type: image/jpeg\r\nContent-Length: "
                        + str(len(jpeg)).encode() + b"\r\n\r\n" + jpeg + b"\r\n"
                    )
                time.sleep(1.0 / STREAM_FPS)
        except (BrokenPipeError, ConnectionError, OSError):
            pass

    def log_message(self, *a):
        pass


def start_stream_server(port):
    server = ThreadingHTTPServer(("0.0.0.0", port), StreamHandler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


# ==========================================
# 8. INITIALISATION DU CLIENT MQTT
# ==========================================

# Création du publisher MQTT
mqtt_client = make_mqtt_client("examguard-detector")

# Association de la fonction de connexion
mqtt_client.on_connect = on_connect

print(
    f"Connexion MQTT à "
    f"{MQTT_HOST}:{MQTT_PORT}..."
)

try:

    # Connexion au broker HiveMQ
    mqtt_client.connect(
        MQTT_HOST,
        MQTT_PORT,
        keepalive=60
    )

except ConnectionRefusedError:

    print(
        "ERREUR : connexion MQTT refusée."
    )

    print(
        "Lance le broker : scripts\\2_START_DEMO.ps1 (ou docker start hivemq-ce)"
    )

    raise SystemExit

except OSError as error:

    print(
        "ERREUR MQTT :",
        error
    )

    raise SystemExit


# Démarrage du traitement MQTT en arrière-plan
mqtt_client.loop_start()


# ==========================================
# 9. INITIALISATION DE YOLO ET DE LA WEBCAM
# ==========================================

# Chargement du modèle YOLO11n
model = YOLO(MODEL_PATH)

# Vérifie que le modèle connaît bien les objets surveillés
known = FORBIDDEN_OBJECTS & set(model.names.values())
if known != FORBIDDEN_OBJECTS:
    print("ATTENTION : classes absentes du modèle :", FORBIDDEN_OBJECTS - known)
    print("Classes du modèle :", sorted(model.names.values()))

# Ouverture de la webcam du PC
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
still_image = None

if args.source and Path(args.source).suffix.lower() in IMAGE_EXTENSIONS:
    # Image fixe : on la ré-analyse en boucle (démo sans webcam)
    still_image = cv2.imread(args.source)
    if still_image is None:
        print("ERREUR : image illisible :", args.source)
        raise SystemExit
    camera = None
elif args.source:
    camera = cv2.VideoCapture(args.source)
else:
    camera = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW)

# Vérification de la caméra
if camera is not None and not camera.isOpened():

    print(
        "ERREUR : caméra / vidéo introuvable"
    )

    mqtt_client.disconnect()
    mqtt_client.loop_stop()

    raise SystemExit


print("\n================================")
print("       EXAMGUARD IoT")
print("================================")

print("Système de surveillance des examens")
print("Modele :", MODEL_PATH)
print("Objets non autorisés :", FORBIDDEN_OBJECTS)
print("Topic MQTT :", MQTT_ALERT_TOPIC)
print("Dossier des captures :", CAPTURES_DIRECTORY)

stream_server = start_stream_server(args.stream_port)
print(f"Flux vidéo : http://127.0.0.1:{args.stream_port}/stream")
if args.show:
    print("Clique dans la fenêtre vidéo et appuie sur q pour quitter.")
else:
    print("Ctrl+C pour arrêter.")


# ==========================================
# 10. DETECTION DES OBJETS EN TEMPS REEL
# ==========================================

try:

    while True:

        # Lecture d'une image depuis la webcam
        if still_image is not None:
            success, frame = True, still_image.copy()
        else:
            success, frame = camera.read()

        if not success:

            print(
                "Fin de la vidéo / impossible de lire la caméra."
            )

            break

        # Analyse de l'image avec YOLO
        results = model.predict(
            source=frame,
            conf=CONFIDENCE_THRESHOLD,
            verbose=False
        )

        # Parcours des objets détectés
        for box in results[0].boxes:

            # Récupération de l'identifiant de classe
            class_id = int(
                box.cls[0]
            )

            # Nom de l'objet reconnu
            object_name = model.names[
                class_id
            ]

            # Score de confiance
            confidence = float(
                box.conf[0]
            )

            # Vérification des objets non autorisés
            if object_name in FORBIDDEN_OBJECTS:

                # Coordonnées du rectangle
                x1, y1, x2, y2 = map(
                    int,
                    box.xyxy[0].tolist()
                )

                # Dessin du rectangle rouge
                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 0, 255),
                    3
                )

                # Texte affiché sur la vidéo
                label = (
                    f"NON AUTORISE: "
                    f"{object_name} "
                    f"{confidence:.2f}"
                )

                # Affichage du nom et de la confiance
                cv2.putText(
                    frame,
                    label,
                    (
                        x1,
                        max(y1 - 10, 25)
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2
                )

                # Vérification du délai anti-répétition
                if alert_allowed(object_name):

                    # Enregistrement de la capture
                    capture_path = save_capture(
                        frame,
                        object_name
                    )

                    # Publication de l'alerte MQTT
                    publish_alert(
                        mqtt_client,
                        object_name,
                        confidence,
                        capture_path
                    )

        # Bandeau "surveillance active" + heure (preuve que le flux est en direct)
        cv2.putText(
            frame,
            "ExamGuard - surveillance active  "
            + datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 200, 0),
            2
        )

        # Mise à disposition de l'image pour le flux web
        publish_frame(frame)

        if args.show:
            cv2.imshow(
                "ExamGuard IoT - Surveillance examen",
                frame
            )
            # Arrêt avec la touche q
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        elif still_image is not None:
            time.sleep(0.1)  # image fixe : évite de saturer le CPU


except KeyboardInterrupt:

    print(
        "\nArrêt demandé avec Ctrl+C."
    )


# ==========================================
# 11. ARRET DU SYSTEME
# ==========================================

finally:

    # Message indiquant l'arrêt du système
    offline_message = {
        "device_id": DEVICE_ID,
        "system": "ExamGuard IoT",
        "status": "offline",
        "timestamp": datetime.now().isoformat()
    }

    # Publication du statut offline
    mqtt_client.publish(
        MQTT_STATUS_TOPIC,
        json.dumps(offline_message),
        qos=1,
        retain=True
    )

    # Délai pour permettre l'envoi du message
    time.sleep(0.5)

    # Libération de la caméra
    if camera is not None:
        camera.release()

    # Fermeture des fenêtres OpenCV
    if args.show:
        cv2.destroyAllWindows()

    # Déconnexion MQTT
    mqtt_client.disconnect()

    # Arrêt de la boucle MQTT
    mqtt_client.loop_stop()

    print("ExamGuard IoT arrêté.")