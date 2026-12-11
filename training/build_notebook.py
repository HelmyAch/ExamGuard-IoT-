"""Génère ExamGuard_train_colab.ipynb à partir des scripts du dossier training/.
Relancer après avoir modifié make_coco_subset.py ou prepare_roboflow.py :
    python training/build_notebook.py
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(True)}


coco_script = (HERE / "make_coco_subset.py").read_text(encoding="utf-8")
rf_script = (HERE / "prepare_roboflow.py").read_text(encoding="utf-8")

cells = [
    md("""
# ExamGuard IoT : entraîner le détecteur d'objets interdits (Google Colab, GPU gratuit)

Fine-tuning de **YOLO11n**. Deux sources de données au choix (cellule 1) :

| `DATASET` | Données | Ce qu'il faut |
|---|---|---|
| `"roboflow"` (recommandé) | Dataset Roboflow Universe pris dans de **vraies salles d'examen** | Compte Roboflow gratuit + clé API |
| `"coco"` | ~2400 photos COCO 2017 (scènes de tous les jours) avec téléphone, laptop, livre, sac | Rien |

**Avant de commencer :** menu **Exécution → Modifier le type d'exécution → GPU T4**, puis **Exécution → Tout exécuter**.
Durée totale : ~35-45 min. À la fin, **`examguard_best.pt`** se télécharge : le copier dans `models\\` du projet sur le PC.

### Clé API Roboflow (une seule fois)
1. Créer un compte gratuit sur https://roboflow.com
2. **Settings → API Keys** : copier la *Private API Key*.
3. Dans Colab : icône **🔑 (Secrets)** à gauche → **Ajouter un secret** nommé `ROBOFLOW_API_KEY`, coller la clé, activer « Accès au notebook ».
   (Sinon le notebook la demande dans un champ masqué.) Ne jamais écrire la clé dans une cellule.
"""),
    md("""
## 1. Choix du dataset
Pour changer de dataset Roboflow : ouvrir son lien Universe, copier l'URL dans `ROBOFLOW_URL`.
Exemples (vérifier les images d'exemple et la licence sur la page avant) :
- Online Proctoring System (person, cell phone, book, laptop, headphone) : `https://universe.roboflow.com/project-2morrow-software-limited/online-proctoring-system-x27ou`
- Exam Cheating Detection (CC BY 4.0) : `https://universe.roboflow.com/alfeen/exam-cheating-detection-j7mtz`
- exam cheating detector (handphone + comportements, CC BY 4.0) : `https://universe.roboflow.com/erian-putra-assyakur-aseh8/exam-cheating-detector`
"""),
    code("""
DATASET = "roboflow"   # "roboflow" ou "coco"
ROBOFLOW_URL = "https://universe.roboflow.com/project-2morrow-software-limited/online-proctoring-system-x27ou"
ROBOFLOW_VERSION = None  # None = dernière version publiée
EPOCHS = 30
"""),
    code("""
!nvidia-smi --query-gpu=name,memory.total --format=csv
!pip install -q ultralytics roboflow
"""),
    md("## 2. Scripts de préparation"),
    code("%%writefile make_coco_subset.py\n" + coco_script),
    code("%%writefile prepare_roboflow.py\n" + rf_script),
    md("## 3. Télécharger et préparer le dataset"),
    code("""
import subprocess, sys
from pathlib import Path

DATA_YAML = None

if DATASET == "roboflow":
    try:
        from getpass import getpass
        from roboflow import Roboflow
        import prepare_roboflow

        try:
            from google.colab import userdata
            api_key = userdata.get("ROBOFLOW_API_KEY")
        except Exception:
            api_key = getpass("Clé API Roboflow : ")

        parts = ROBOFLOW_URL.rstrip("/").split("universe.roboflow.com/")[1].split("/")
        workspace, project_id = parts[0], parts[1]
        if ROBOFLOW_VERSION is None and len(parts) >= 4 and parts[2] in ("dataset", "model") and parts[3].isdigit():
            ROBOFLOW_VERSION = int(parts[3])

        project = Roboflow(api_key=api_key).workspace(workspace).project(project_id)
        if ROBOFLOW_VERSION is None:
            ROBOFLOW_VERSION = max(int(v.version) for v in project.versions())
        print(f"Téléchargement {workspace}/{project_id} version {ROBOFLOW_VERSION}...")
        ds = project.version(ROBOFLOW_VERSION).download("yolov8", location="/content/datasets/roboflow", overwrite=True)
        DATA_YAML = str(prepare_roboflow.main(ds.location))
    except Exception as error:
        print("\\n" + "!" * 70)
        print("ÉCHEC du dataset Roboflow :", repr(error))
        print("Vérifie la clé API et l'URL. Repli sur le dataset COCO.")
        print("!" * 70 + "\\n")
        DATASET = "coco"

if DATASET == "coco":
    subprocess.run([sys.executable, "make_coco_subset.py", "--out", "/content/datasets/examguard",
                    "--train", "2000", "--val", "400"], check=True)
    DATA_YAML = "/content/datasets/examguard/data.yaml"

import yaml
cfg = yaml.safe_load(open(DATA_YAML))
VAL_DIR = str(Path(cfg["path"]) / cfg["val"])
print("Dataset :", DATASET, "|", DATA_YAML)
print("Classes :", list(cfg["names"].values()))
"""),
    md("""
## 4. Entraînement
`patience=15` arrête tout seul si le modèle ne progresse plus.
Si Colab coupe la session : `model = YOLO('/content/runs/examguard/weights/last.pt'); model.train(resume=True)`.
"""),
    code("""
from ultralytics import YOLO

model = YOLO("yolo11n.pt")  # pré-entraîné sur COCO, on le spécialise
model.train(
    data=DATA_YAML,
    epochs=EPOCHS,
    imgsz=640,
    batch=32,
    patience=15,
    project="/content/runs",
    name="examguard",
    exist_ok=True,
)
BEST = str(model.trainer.best)
print("Meilleur modèle :", BEST)
"""),
    md("## 5. Évaluation (mAP par classe) et courbes"),
    code("""
from IPython.display import Image, display

best = YOLO(BEST)
metrics = best.val(data=DATA_YAML, imgsz=640)
print(f"mAP50 = {metrics.box.map50:.3f}   mAP50-95 = {metrics.box.map:.3f}")
for i, name in best.names.items():
    print(f"  {name:<14} mAP50-95 = {metrics.box.maps[i]:.3f}")

display(Image("/content/runs/examguard/results.png", width=900))
display(Image("/content/runs/examguard/confusion_matrix_normalized.png", width=600))
"""),
    md("## 6. Exemples de prédictions sur la validation"),
    code("""
import glob
for path in sorted(glob.glob(VAL_DIR + "/*.jpg"))[:6]:
    r = best.predict(path, conf=0.35, verbose=False)[0]
    r.save(filename="/content/pred.jpg")
    display(Image("/content/pred.jpg", width=500))
"""),
    md("## 7. Télécharger le modèle (et copie sur Google Drive, optionnel)"),
    code("""
import shutil
shutil.copy(BEST, "/content/examguard_best.pt")
print("Classes du modèle :", list(best.names.values()))

from google.colab import files
files.download("/content/examguard_best.pt")

# Optionnel : garder une copie sur Drive
# from google.colab import drive
# drive.mount("/content/drive")
# shutil.copy(BEST, "/content/drive/MyDrive/examguard_best.pt")
"""),
    md("""
## 8. Utiliser le modèle sur le PC
1. Copier `examguard_best.pt` dans le dossier `models\\` du projet ExamGuard.
2. Dans `.env`, mettre dans `FORBIDDEN_OBJECTS` les classes à surveiller (la cellule 3 affiche une ligne toute prête pour un dataset Roboflow).
3. Relancer `scripts\\2_START_DEMO.ps1`. Le détecteur affiche `Modele : ...examguard_best.pt` au démarrage, et prévient si une classe de `FORBIDDEN_OBJECTS` n'existe pas dans le modèle.

(Pour revenir au modèle COCO d'origine : `MODEL_PATH=yolo11n.pt` dans `.env`.)
"""),
]

nb = {
    "cells": cells,
    "metadata": {
        "accelerator": "GPU",
        "colab": {"provenance": [], "gpuType": "T4"},
        "kernelspec": {"name": "python3", "display_name": "Python 3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 0,
}
out = HERE / "ExamGuard_train_colab.ipynb"
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print("Notebook écrit :", out)
