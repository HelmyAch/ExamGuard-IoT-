"""
Prépare un dataset exporté de Roboflow (format "YOLOv8") pour ExamGuard.

1. Renomme les classes vers les noms utilisés par ExamGuard
   (ex. "phone", "Mobile", "handphone" -> "cell phone"), et fusionne
   les classes qui deviennent identiques (fichiers labels réécrits).
2. Réécrit data.yaml avec des chemins absolus (les "../train/images"
   de Roboflow cassent souvent l'entraînement).

Usage :
    python prepare_roboflow.py /content/datasets/roboflow
"""

import re
import sys
from pathlib import Path

import yaml

# Alias (en minuscules, sans ponctuation) -> nom ExamGuard
ALIASES = {
    "cell phone": "cell phone", "cellphone": "cell phone", "phone": "cell phone",
    "mobile": "cell phone", "mobile phone": "cell phone", "smartphone": "cell phone",
    "handphone": "cell phone", "hand phone": "cell phone", "telephone": "cell phone",
    "laptop": "laptop", "computer": "laptop", "notebook computer": "laptop",
    "book": "book", "books": "book", "notebook": "book", "paper": "book",
    "chit": "book", "cheat sheet": "book", "note": "book", "notes": "book",
    "backpack": "backpack", "bag": "backpack", "school bag": "backpack",
    "headphone": "headphones", "headphones": "headphones", "earphone": "headphones",
    "earphones": "headphones", "earbuds": "headphones", "headset": "headphones",
    "calculator": "calculator", "smartwatch": "smartwatch", "smart watch": "smartwatch",
    "watch": "smartwatch", "person": "person", "student": "person",
}


def canonical(name):
    key = re.sub(r"[\s_\-]+", " ", str(name).strip().lower())
    return ALIASES.get(key, str(name).strip())


def main(src):
    src = Path(src).resolve()
    data = yaml.safe_load((src / "data.yaml").read_text(encoding="utf-8"))
    names = data["names"]
    old_names = [names[i] for i in sorted(names)] if isinstance(names, dict) else list(names)

    new_names = []
    remap = {}
    for old_id, old in enumerate(old_names):
        new = canonical(old)
        if new not in new_names:
            new_names.append(new)
        remap[old_id] = new_names.index(new)
        if new != old:
            print(f"  classe {old!r} -> {new!r}")

    splits = {s: src / s / "images" for s in ("train", "valid", "test") if (src / s / "images").is_dir()}
    if "train" not in splits:
        raise SystemExit(f"Pas de dossier train/images dans {src}")

    if any(old != new for old, new in remap.items()):
        changed = 0
        for split in splits:
            for label in (src / split / "labels").glob("*.txt"):
                lines = []
                for line in label.read_text().splitlines():
                    parts = line.split()
                    if parts:
                        parts[0] = str(remap[int(parts[0])])
                        lines.append(" ".join(parts))
                label.write_text("\n".join(lines) + ("\n" if lines else ""))
                changed += 1
        print(f"  {changed} fichiers labels renumérotés")

    val = "valid" if "valid" in splits else ("test" if "test" in splits else "train")
    if val == "train":
        print("ATTENTION : pas de split valid/test, la validation utilise train (score optimiste)")
    out = {
        "path": src.as_posix(),
        "train": "train/images",
        "val": f"{val}/images",
        "names": dict(enumerate(new_names)),
    }
    if "test" in splits:
        out["test"] = "test/images"
    (src / "data.yaml").write_text(yaml.safe_dump(out, allow_unicode=True, sort_keys=False), encoding="utf-8")

    counts = {s: len(list(p.glob("*"))) for s, p in splits.items()}
    print("Images :", counts)
    print("Classes :", new_names)
    print("Pour ExamGuard (.env) : FORBIDDEN_OBJECTS=" + ",".join(
        n for n in new_names
        if n.lower() not in {"person", "normal", "invigilator", "tv"} and not n.lower().startswith("non")
    ))
    return src / "data.yaml"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
