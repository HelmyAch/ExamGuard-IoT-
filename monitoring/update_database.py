import sqlite3

from pathlib import Path

# Base créée par monitoring/subscriber.py
DATABASE_PATH = Path(__file__).resolve().parent.parent / "database" / "examguard.db"

with sqlite3.connect(DATABASE_PATH) as connection:
    columns = connection.execute(
        "PRAGMA table_info(detections)"
    ).fetchall()

    column_names = {
        column[1]
        for column in columns
    }

    if "capture_path" not in column_names:
        connection.execute("""
            ALTER TABLE detections
            ADD COLUMN capture_path TEXT
        """)

        connection.commit()

        print("Colonne capture_path ajoutée.")
    else:
        print("La colonne capture_path existe déjà.")