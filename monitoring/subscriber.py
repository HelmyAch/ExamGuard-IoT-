import json
import os
import sqlite3

import paho.mqtt.client as mqtt


# ==========================================
# 1. CONFIGURATION MQTT
# ==========================================

# Adresse du broker HiveMQ
MQTT_HOST = "localhost"

# Port MQTT
MQTT_PORT = 1883

# Topic utilisé par ExamGuard
MQTT_TOPIC = "mp2l/helmi/examguard/alert"


# ==========================================
# 2. CONFIGURATION SQLITE
# ==========================================

# Dossier contenant la base de données
DATABASE_DIRECTORY = "database"

# Nouvelle base spécifique à ExamGuard
DATABASE_PATH = "database/examguard.db"


# ==========================================
# 3. INITIALISATION DE LA BASE
# ==========================================

def initialize_database():
    """
    Crée la base de données ExamGuard et
    la table des détections si nécessaire.
    """

    os.makedirs(
        DATABASE_DIRECTORY,
        exist_ok=True
    )

    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL,
                object_name TEXT NOT NULL,
                confidence REAL NOT NULL,
                location TEXT,
                capture_path TEXT,
                detected_at TEXT NOT NULL,
                mqtt_topic TEXT NOT NULL,
                mqtt_qos INTEGER NOT NULL
            )
        """)

        # Vérification des colonnes existantes
        columns = connection.execute(
            "PRAGMA table_info(detections)"
        ).fetchall()

        column_names = {
            column[1]
            for column in columns
        }

        # Ajout de capture_path si nécessaire
        if "capture_path" not in column_names:

            connection.execute("""
                ALTER TABLE detections
                ADD COLUMN capture_path TEXT
            """)

            print(
                "Colonne capture_path ajoutée."
            )

        connection.commit()

    print(
        "Base ExamGuard initialisée :",
        DATABASE_PATH
    )


# ==========================================
# 4. ENREGISTREMENT DES DETECTIONS
# ==========================================

def save_detection(data, topic, qos):
    """
    Enregistre une alerte reçue via MQTT
    dans la base de données SQLite.
    """

    # Champs obligatoires
    required_fields = {
        "device_id",
        "object",
        "confidence",
        "timestamp"
    }

    missing_fields = required_fields - data.keys()

    if missing_fields:

        print(
            "Message ignoré, champs manquants :",
            missing_fields
        )

        return False

    # Extraction des données
    device_id = str(data["device_id"])

    object_name = str(data["object"])

    confidence = float(
        data["confidence"]
    )

    location = str(
        data.get("location", "salle_examen")
    )

    capture_path = str(
        data.get("capture_path", "")
    )

    timestamp = str(
        data["timestamp"]
    )

    # Enregistrement SQLite
    with sqlite3.connect(DATABASE_PATH) as connection:

        connection.execute("""
            INSERT INTO detections (
                device_id,
                object_name,
                confidence,
                location,
                capture_path,
                detected_at,
                mqtt_topic,
                mqtt_qos
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            device_id,
            object_name,
            confidence,
            location,
            capture_path,
            timestamp,
            topic,
            qos
        ))

        connection.commit()

    return True


# ==========================================
# 5. CONNEXION AU BROKER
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

        print(
            "Connexion réussie au broker HiveMQ"
        )

        client.subscribe(
            MQTT_TOPIC,
            qos=1
        )

        print(
            "Abonnement au topic :",
            MQTT_TOPIC
        )

        print(
            "En attente des alertes ExamGuard..."
        )

    else:

        print(
            "Connexion refusée :",
            reason_code
        )


# ==========================================
# 6. RECEPTION DES ALERTES MQTT
# ==========================================

def on_message(client, userdata, message):
    """
    Fonction appelée lorsqu'un message
    MQTT est reçu sur le topic ExamGuard.
    """

    try:

        # Décodage du message MQTT
        payload = message.payload.decode(
            "utf-8"
        )

        # Conversion du JSON en dictionnaire
        data = json.loads(payload)

        if not isinstance(data, dict):
            print("Message ignoré : JSON non valide.")
            return

        # Enregistrement dans SQLite
        saved = save_detection(
            data,
            message.topic,
            message.qos
        )

        # Récupération du chemin de capture
        capture_path = data.get(
            "capture_path",
            ""
        )

        # Affichage de l'alerte
        print("\n================================")
        print("          EXAMGUARD IoT")
        print("================================")

        print("OBJET NON AUTORISÉ DÉTECTÉ")

        print(
            "Appareil   :",
            data.get("device_id")
        )

        print(
            "Objet      :",
            data.get("object")
        )

        print(
            "Confiance  :",
            data.get("confidence")
        )

        print(
            "Lieu       :",
            data.get("location")
        )

        print(
            "Date       :",
            data.get("timestamp")
        )

        print(
            "Topic      :",
            message.topic
        )

        print(
            "QoS        :",
            message.qos
        )

        if capture_path:

            print(
                "Capture    :",
                capture_path
            )

        else:

            print(
                "Capture    : aucune"
            )

        if saved:

            print(
                "SQLite     : enregistré"
            )

        else:

            print(
                "SQLite     : non enregistré"
            )

        print("================================")

    except UnicodeDecodeError as error:

        print(
            "Erreur d'encodage :",
            error
        )

    except json.JSONDecodeError as error:

        print(
            "JSON invalide :",
            error
        )

    except (TypeError, ValueError) as error:

        print(
            "Valeur invalide :",
            error
        )

    except sqlite3.Error as error:

        print(
            "Erreur SQLite :",
            error
        )


# ==========================================
# 7. DEMARRAGE DU SUBSCRIBER
# ==========================================

# Initialisation de la base de données
initialize_database()

# Création du client MQTT
client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="examguard-monitoring-helmi"
)

# Association des callbacks
client.on_connect = on_connect
client.on_message = on_message

print(
    f"Connexion à {MQTT_HOST}:{MQTT_PORT}..."
)

try:

    # Connexion au broker HiveMQ
    client.connect(
        MQTT_HOST,
        MQTT_PORT,
        keepalive=60
    )

    # Écoute permanente des messages
    client.loop_forever()

except ConnectionRefusedError:

    print(
        "Connexion MQTT refusée."
    )

    print(
        "Vérifie le broker avec : docker ps"
    )

except OSError as error:

    print(
        "Erreur MQTT :",
        error
    )

except KeyboardInterrupt:

    print(
        "\nArrêt du subscriber ExamGuard."
    )

finally:

    # Déconnexion du broker
    client.disconnect()