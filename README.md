# ExamGuard IoT

Surveillance d'examen : une webcam + YOLO détecte les objets interdits (téléphone, ordinateur, livre, sac), envoie une alerte MQTT, l'enregistre dans SQLite et l'affiche sur un site web avec la caméra en direct.

```
Webcam ──> detector/forbidden_detection.py (YOLO11n) ──> flux vidéo MJPEG http://IP:8081/stream
              │  capture JPEG dans captures/examguard/
              │  MQTT  topic mp2l/helmi/examguard/alert (+ /status)
              ▼
        Broker MQTT (HiveMQ Docker, broker Python intégré, ou broker cloud)
              │
        monitoring/subscriber.py ──> database/examguard.db (SQLite)
                                            │
                                   monitoring/web_dashboard.py : site http://IP:8080
                                   (vidéo en direct + alertes, rafraîchi chaque seconde)
```

## 1. Installation (une seule fois, ~10 min)

Prérequis : Python 3.10+ (testé avec 3.14) sur Windows.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\1_INSTALL.ps1
```

Crée `.venv`, installe PyTorch CPU + ultralytics + OpenCV + paho-mqtt + amqtt, crée `.env` et télécharge `yolo11n.pt`.

## 2. Lancer la démo

```powershell
powershell -ExecutionPolicy Bypass -File scripts\2_START_DEMO.ps1
```

Ouvre les fenêtres Broker (si besoin), Subscriber, Web et Détecteur, puis le navigateur sur le site.
- Broker : si `MQTT_HOST=localhost`, le script utilise HiveMQ CE dans Docker si Docker Desktop tourne, sinon le broker Python intégré (`broker/local_broker.py`). Pas besoin de Docker.
- Autre webcam : `-Camera 1`
- Sans webcam : `-Source samples\test_backpack.jpg` (une image ou une vidéo)
- Arrêt : Ctrl+C dans la fenêtre Détecteur (option `--show` pour ajouter une fenêtre OpenCV, touche **q** pour quitter).

Tests rapides (broker lancé) :

```powershell
.venv\Scripts\python.exe tests\publisher.py "cell phone"   # envoie une fausse alerte
.venv\Scripts\python.exe tests\subscriber.py               # affiche les messages MQTT bruts
.venv\Scripts\python.exe monitoring\show_history.py        # 20 dernières alertes en console
```

### Site web (dashboard)

Le site est le seul dashboard : caméra en direct (flux MJPEG du détecteur sur le port 8081), alerte rouge avec bip sonore (bouton « Activer le son »), compteurs, dernière capture et historique. Il s'ouvre automatiquement au lancement de la démo :

- Sur le PC : http://127.0.0.1:8080
- Depuis un téléphone connecté au même Wi-Fi : `http://<IP du PC>:8080` (l'adresse exacte est affichée dans la fenêtre « ExamGuard - Web »). La vidéo vient de `http://<IP du PC>:8081/stream`.
- Le pare-feu Windows peut demander d'autoriser Python : accepter (réseau privé).

Lancement manuel : `.venv\Scripts\python.exe monitoring\web_dashboard.py`.
## 3. Configuration (`.env`)

| Variable | Rôle |
|---|---|
| `MQTT_HOST`, `MQTT_PORT` | Broker (défaut `localhost:1883`) |
| `MQTT_TLS`, `MQTT_USERNAME`, `MQTT_PASSWORD` | Pour un broker cloud gratuit (EMQX Serverless, HiveMQ Cloud) : port 8883, `MQTT_TLS=true` |
| `MQTT_TOPIC_PREFIX` | Préfixe des topics (`.../alert`, `.../status`) |
| `DEVICE_ID`, `LOCATION` | Identifiant du PC et nom de la salle dans les alertes |
| `MODEL_PATH` | Vide = `models/examguard_best.pt` s'il existe, sinon `yolo11n.pt` |
| `CONFIDENCE_THRESHOLD`, `ALERT_DELAY` | Seuil YOLO (0.35) et délai anti-répétition par objet (5 s) |
| `FORBIDDEN_OBJECTS` | Classes du modèle qui déclenchent une alerte (défaut `cell phone,laptop,book,backpack`) |

`.env` n'est jamais commité (mots de passe).

## 4. Entraîner un meilleur modèle sur Google Colab (gratuit)

Le YOLO11n COCO de base rate souvent les petits objets (téléphone, livre). On le spécialise :

1. Ouvrir https://colab.research.google.com → **Importer** → `training/ExamGuard_train_colab.ipynb`
2. **Exécution → Modifier le type d'exécution → GPU T4**
3. Cellule 1 : choisir le dataset (`DATASET = "roboflow"` ou `"coco"`)
4. **Exécution → Tout exécuter** (~35-45 min)
5. `examguard_best.pt` se télécharge : le mettre dans `models\`, ajuster `FORBIDDEN_OBJECTS` dans `.env`, relancer la démo.

**Deux datasets possibles :**

| | Roboflow (recommandé) | COCO |
|---|---|---|
| Images | Vraies salles d'examen / surveillance (Roboflow Universe) | Scènes de tous les jours, ~2400 photos |
| Classes | Selon le dataset (ex. cell phone, book, laptop, headphones) | cell phone, laptop, book, backpack |
| Prérequis | Compte Roboflow gratuit + clé API dans les **Secrets** Colab (`ROBOFLOW_API_KEY`) | Aucun |

Par défaut le notebook prend le dataset « Online Proctoring System ». N'importe quel dataset Universe marche : coller son URL dans `ROBOFLOW_URL`. Si le téléchargement Roboflow échoue (clé, URL), le notebook le signale et passe automatiquement sur COCO.

Scripts (utilisables aussi en local) :
- `training/prepare_roboflow.py <dossier>` : renomme les classes Roboflow vers les noms ExamGuard (« phone », « Mobile », « handphone » → `cell phone`, etc.), fusionne les doublons, corrige `data.yaml`, et affiche la ligne `FORBIDDEN_OBJECTS=` à mettre dans `.env`.
- `training/make_coco_subset.py --out datasets\examguard --train 2000 --val 400` : sous-ensemble COCO équilibré au format YOLO.
- `training/build_notebook.py` : régénère le notebook après une modification de ces scripts.

## Structure

| Dossier | Contenu |
|---|---|
| `config.py` | Lecture de `.env`, chemins absolus, création du client MQTT (TLS/identifiants) |
| `detector/` | `forbidden_detection.py` (programme principal), `camera_test.py`, `yolo_test.py` |
| `monitoring/` | `subscriber.py` (MQTT → SQLite), `web_dashboard.py` + `web/index.html` (site), `show_history.py` |
| `broker/` | Broker MQTT Python de secours |
| `tests/` | Publisher / subscriber MQTT de test |
| `training/` | Notebook Colab + scripts de dataset (COCO, Roboflow) |
| `samples/` | Images COCO de test (licence CC BY 4.0) pour la démo sans webcam |
