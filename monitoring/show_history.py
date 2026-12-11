import sqlite3


from pathlib import Path

# Base créée par monitoring/subscriber.py
DATABASE_PATH = Path(__file__).resolve().parent.parent / "database" / "examguard.db"


with sqlite3.connect(DATABASE_PATH) as connection:
    cursor = connection.execute("""
        SELECT
            id,
            object_name,
            confidence,
            location,
            detected_at
        FROM detections
        ORDER BY id DESC
        LIMIT 20
    """)

    rows = cursor.fetchall()


if not rows:
    print("Aucune détection enregistrée.")

else:
    print("\nHISTORIQUE DES DÉTECTIONS")
    print("-" * 85)

    print(
        f"{'ID':<5}"
        f"{'Objet':<18}"
        f"{'Confiance':<14}"
        f"{'Lieu':<18}"
        f"{'Date'}"
    )

    print("-" * 85)

    for row in rows:
        detection_id = row[0]
        object_name = row[1]
        confidence = row[2]
        location = row[3]
        detected_at = row[4]

        print(
            f"{detection_id:<5}"
            f"{object_name:<18}"
            f"{confidence:<14.2f}"
            f"{location:<18}"
            f"{detected_at}"
        )

    print("-" * 85)
    print("Nombre affiché :", len(rows))