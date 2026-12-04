import sqlite3
from pathlib import Path


def get_connection(db_path):
    """Return a fresh connection with rows accessible by column name."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database(db_path):
    """Create the sleep_records table if it does not exist."""
    connection = get_connection(db_path)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sleep_records (
                id INTEGER PRIMARY KEY,
                person_id INTEGER,
                gender TEXT,
                age INTEGER,
                occupation TEXT,
                sleep_duration REAL,
                sleep_quality INTEGER,
                physical_activity INTEGER,
                stress_level INTEGER,
                bmi_category TEXT,
                heart_rate INTEGER,
                daily_steps INTEGER,
                sleep_disorder TEXT,
                systolic INTEGER,
                diastolic INTEGER
            )
        """)
        connection.commit()
    finally:
        connection.close()
