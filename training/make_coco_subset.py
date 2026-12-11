"""
Construit un petit dataset YOLO "objets interdits en examen" à partir de COCO 2017.

Classes gardées (mêmes noms que COCO, donc le dashboard reste compatible) :
    0 cell phone, 1 laptop, 2 book, 3 backpack

Seules les annotations (~250 Mo) et les images choisies sont téléchargées,
pas tout COCO (~20 Go).

Usage :
    python make_coco_subset.py --out datasets/examguard --train 2000 --val 400
"""

import argparse
import json
import random
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CLASSES = ["cell phone", "laptop", "book", "backpack"]
ANNOTATIONS_URL = "http://images.cocodataset.org/annotations/annotations_trainval2017.zip"
IMAGE_URL = "http://images.cocodataset.org/{split}/{file_name}"


def download(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not dest.exists():
        tmp = dest.with_suffix(dest.suffix + ".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.rename(dest)
    return dest


def build_split(coco_json, coco_split, out_dir, yolo_split, limit, seed):
    data = json.loads(coco_json)
    name_to_cat = {c["name"]: c["id"] for c in data["categories"]}
    cat_to_class = {name_to_cat[n]: i for i, n in enumerate(CLASSES)}
    images = {img["id"]: img for img in data["images"]}

    # Annotations des 4 classes, regroupées par image (on ignore les "crowd")
    per_image = {}
    for ann in data["annotations"]:
        if ann["category_id"] in cat_to_class and not ann.get("iscrowd"):
            per_image.setdefault(ann["image_id"], []).append(ann)

    # Échantillon équilibré : on prend d'abord les images de la classe la plus rare
    by_class = {i: [] for i in range(len(CLASSES))}
    for image_id, anns in per_image.items():
        for cls in {cat_to_class[a["category_id"]] for a in anns}:
            by_class[cls].append(image_id)
    rng = random.Random(seed)
    chosen, per_class_quota = [], limit // len(CLASSES)
    for cls in sorted(by_class, key=lambda c: len(by_class[c])):
        taken = set(chosen)
        pool = [i for i in by_class[cls] if i not in taken]
        rng.shuffle(pool)
        chosen.extend(pool[:per_class_quota])
    taken = set(chosen)
    remaining = [i for i in per_image if i not in taken]
    rng.shuffle(remaining)
    chosen.extend(remaining[: max(0, limit - len(chosen))])

    img_dir = out_dir / "images" / yolo_split
    lbl_dir = out_dir / "labels" / yolo_split
    img_dir.mkdir(parents=True, exist_ok=True)
    lbl_dir.mkdir(parents=True, exist_ok=True)

    counts = [0] * len(CLASSES)
    for image_id in chosen:
        img = images[image_id]
        w, h = img["width"], img["height"]
        lines = []
        for ann in per_image[image_id]:
            x, y, bw, bh = ann["bbox"]
            if bw < 2 or bh < 2:
                continue
            cls = cat_to_class[ann["category_id"]]
            counts[cls] += 1
            lines.append(
                f"{cls} {(x + bw / 2) / w:.6f} {(y + bh / 2) / h:.6f} {bw / w:.6f} {bh / h:.6f}"
            )
        stem = Path(img["file_name"]).stem
        (lbl_dir / f"{stem}.txt").write_text("\n".join(lines) + "\n")

    def fetch(image_id):
        img = images[image_id]
        download(
            IMAGE_URL.format(split=coco_split, file_name=img["file_name"]),
            img_dir / img["file_name"],
        )

    with ThreadPoolExecutor(max_workers=32) as pool:
        list(pool.map(fetch, chosen))

    print(f"{yolo_split}: {len(chosen)} images | objets : "
          + ", ".join(f"{n}={c}" for n, c in zip(CLASSES, counts)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="datasets/examguard")
    parser.add_argument("--train", type=int, default=2000, help="nb d'images d'entraînement")
    parser.add_argument("--val", type=int, default=400, help="nb d'images de validation")
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    cache = out_dir.parent / "_coco_cache"
    zip_path = download(ANNOTATIONS_URL, cache / "annotations_trainval2017.zip")

    with zipfile.ZipFile(zip_path) as z:
        if args.val:
            build_split(z.read("annotations/instances_val2017.json"),
                        "val2017", out_dir, "val", args.val, args.seed)
        if args.train:
            build_split(z.read("annotations/instances_train2017.json"),
                        "train2017", out_dir, "train", args.train, args.seed)

    yaml_path = out_dir / "data.yaml"
    yaml_path.write_text(
        f"path: {out_dir.as_posix()}\n"
        "train: images/train\n"
        "val: images/val\n"
        "names:\n" + "".join(f"  {i}: {n}\n" for i, n in enumerate(CLASSES))
    )
    print("Dataset prêt :", yaml_path)


if __name__ == "__main__":
    main()
