import sqlite3

DATABASE_PATH = "database/detections.db"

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