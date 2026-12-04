import logging
import sqlite3

import pandas as pd

from .database import get_connection, initialize_database

logger = logging.getLogger(__name__)

SLEEP_COLUMNS = [
    "person_id", "gender", "age", "occupation", "sleep_duration",
    "sleep_quality", "physical_activity", "stress_level", "bmi_category",
    "heart_rate", "daily_steps", "sleep_disorder", "systolic", "diastolic",
]
NUMERIC_COLUMNS = [
    "age", "sleep_duration", "sleep_quality", "physical_activity",
    "stress_level", "heart_rate", "daily_steps", "systolic", "diastolic",
]


class SleepStorage:
    def __init__(self, db_path="data/sleep.db"):
        self.db_path = db_path
        initialize_database(self.db_path)

    def save(self, df):
        """Replace all sleep rows in one transaction."""
        connection = get_connection(self.db_path)
        try:
            data = df[SLEEP_COLUMNS]
            rows = data.astype(object).where(
                pd.notna(data), None
            ).itertuples(index=False, name=None)

            placeholders = ", ".join("?" * len(SLEEP_COLUMNS))
            connection.execute("DELETE FROM sleep_records")
            connection.executemany(
                f"""INSERT INTO sleep_records ({", ".join(SLEEP_COLUMNS)})
                    VALUES ({placeholders})""",
                list(rows)
            )
            connection.commit()
            logger.debug("Stored sleep records in SQLite: rows=%s", len(df))
        except sqlite3.Error:
            connection.rollback()
            raise
        finally:
            connection.close()

    def get(self):
        """Return all sleep columns as a DataFrame."""
        connection = get_connection(self.db_path)
        try:
            rows = connection.execute(
                f"SELECT {', '.join(SLEEP_COLUMNS)} FROM sleep_records ORDER BY id"
            ).fetchall()
            return pd.DataFrame(
                [dict(row) for row in rows],
                columns=SLEEP_COLUMNS
            )
        finally:
            connection.close()

    def select_columns(self, columns, limit=5):
        """Return id plus requested columns."""
        if not columns:
            logger.error("Select at least one column")
            raise ValueError("Select at least one column")

        for column in columns:
            if column not in SLEEP_COLUMNS:
                logger.error("Unsupported column: %s", column)
                raise ValueError(f"Unsupported column: {column}")

        selected_columns = ", ".join(["id"] + columns)
        connection = get_connection(self.db_path)
        try:
            rows = connection.execute(
                f"SELECT {selected_columns} FROM sleep_records ORDER BY id LIMIT ?",
                (limit,)
            ).fetchall()
            result = [dict(row) for row in rows]
            logger.debug("Selected sleep rows: %s", len(result))
            return result
        finally:
            connection.close()

    def count_records(self):
        """Count stored records."""
        connection = get_connection(self.db_path)
        try:
            row = connection.execute(
                "SELECT COUNT(*) FROM sleep_records"
            ).fetchone()
            return row[0]
        finally:
            connection.close()

    def query_records(self, columns, min_sleep_quality, limit):
        """Filter and sort records using SQL."""
        if not columns:
            logger.error("Select at least one column")
            raise ValueError("Select at least one column")

        for column in columns:
            if column not in SLEEP_COLUMNS:
                logger.error("Unsupported column: %s", column)
                raise ValueError(f"Unsupported column: {column}")

        selected_columns = ", ".join(["id"] + columns)
        connection = get_connection(self.db_path)
        try:
            rows = connection.execute(
                f"""SELECT {selected_columns}
                    FROM sleep_records
                    WHERE sleep_quality >= ?
                    ORDER BY sleep_quality DESC, id ASC
                    LIMIT ?""",
                (min_sleep_quality, limit)
            ).fetchall()
            result = [dict(row) for row in rows]
            logger.debug(
                "Queried records: columns=%s, returned_rows=%s",
                columns, len(result)
            )
            return result
        finally:
            connection.close()
