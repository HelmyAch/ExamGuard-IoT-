import cv2
import time
import json

from pathlib import Path
from datetime import datetime
from ultralytics import YOLO
import paho.mqtt.client as mqtt


# ==========================================
# 1. CONFIGURATION MQTT
# ==========================================

# Adresse du broker HiveMQ local
MQTT_HOST = "localhost"

# Port standard MQTT
MQTT_PORT = 1883

# Topic pour publier les alertes
MQTT_ALERT_TOPIC = "mp2l/helmi/examguard/alert"

# Topic pour publier l'état du système
MQTT_STATUS_TOPIC = "mp2l/helmi/examguard/status"


# ==========================================
# 2. CONFIGURATION DU MODELE YOLO
# ==========================================

# Modèle Deep Learning pré-entraîné
MODEL_PATH = "yolo11n.pt"

# Objets non autorisés dans la salle d'examen
FORBIDDEN_OBJECTS = {
    "cell phone",
    "laptop",
    "book",
    "backpack"
}

# Seuil minimal de confiance
CONFIDENCE_THRESHOLD = 0.35

# Délai entre deux alertes du même type
ALERT_DELAY = 5

# Historique des dernières alertes
last_alert_times = {}


# ==========================================
# 3. DOSSIER DES CAPTURES
# ==========================================

# Dossier spécifique au projet ExamGuard
CAPTURES_DIRECTORY = Path("captures/examguard")

# Création automatique du dossier
CAPTURES_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True
)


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
            "device_id": "pc-helmi",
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
        "device_id": "pc-helmi",
        "system": "ExamGuard IoT",
        "event": "unauthorized_object",
        "object": object_name,
        "confidence": round(confidence, 2),
        "location": "salle_examen",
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
# 8. INITIALISATION DU CLIENT MQTT
# ==========================================

# Création du publisher MQTT
mqtt_client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="examguard-detector-helmi"
)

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
        "Exécute : docker start hivemq-ce"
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

# Ouverture de la webcam du PC
camera = cv2.VideoCapture(
    0,
    cv2.CAP_DSHOW
)

# Vérification de la caméra
if not camera.isOpened():

    print(
        "ERREUR : caméra introuvable"
    )

    mqtt_client.disconnect()
    mqtt_client.loop_stop()

    raise SystemExit


print("\n================================")
print("       EXAMGUARD IoT")
print("================================")

print("Système de surveillance des examens")
print("Objets non autorisés :", FORBIDDEN_OBJECTS)
print("Topic MQTT :", MQTT_ALERT_TOPIC)
print("Dossier des captures :", CAPTURES_DIRECTORY)

print(
    "Clique dans la fenêtre vidéo "
    "et appuie sur q pour quitter."
)


# ==========================================
# 10. DETECTION DES OBJETS EN TEMPS REEL
# ==========================================

try:

    while True:

        # Lecture d'une image depuis la webcam
        success, frame = camera.read()

        if not success:

            print(
                "Impossible de lire la caméra."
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

        # Affichage du flux vidéo
        cv2.imshow(
            "ExamGuard IoT - Surveillance examen",
            frame
        )

        # Arrêt avec la touche q
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break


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
        "device_id": "pc-helmi",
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
    camera.release()

    # Fermeture des fenêtres OpenCV
    cv2.destroyAllWindows()

    # Déconnexion MQTT
    mqtt_client.disconnect()

    # Arrêt de la boucle MQTT
    mqtt_client.loop_stop()

    print("ExamGuard IoT arrêté.")