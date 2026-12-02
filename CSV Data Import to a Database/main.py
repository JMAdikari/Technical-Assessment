import csv
import sqlite3
from contextlib import closing
from pathlib import Path


FOLDER = Path(__file__).resolve().parent
CSV_FILE = FOLDER / "users.csv"
DATABASE_FILE = FOLDER / "users.db"


def import_users():
    with CSV_FILE.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if not {"Name", "Email"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV file must contain Name and Email columns.")

        users = []
        for line_number, row in enumerate(reader, start=2):
            name = (row.get("Name") or "").strip()
            email = (row.get("Email") or "").strip()
            if not name or not email:
                raise ValueError(f"Name and Email are required on CSV line {line_number}.")
            users.append((name, email))

    with closing(sqlite3.connect(DATABASE_FILE)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE
                )
                """
            )
            previous_count = connection.total_changes
            connection.executemany(
                "INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)",
                users,
            )
            imported_count = connection.total_changes - previous_count
            records = connection.execute(
                "SELECT name, email FROM users ORDER BY id"
            ).fetchall()

    print(f"Imported {imported_count} new user(s) from {CSV_FILE.name}.")
    print("\nUsers stored in the database:")
    for name, email in records:
        print(f"- {name} | {email}")


if __name__ == "__main__":
    try:
        import_users()
    except (OSError, sqlite3.Error, ValueError, csv.Error) as error:
        print(f"Could not import users: {error}")
