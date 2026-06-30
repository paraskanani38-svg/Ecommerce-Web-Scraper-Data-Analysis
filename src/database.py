"""
src/database.py
-----------
Handles all SQLite database operations for this project.

Why a separate module:
    Keeping database logic out of cleaner.py and scraper.py means each
    file has a single responsibility (separation of concerns). If we ever
    swapped SQLite for PostgreSQL, only this file would need to change.

This module creates database/books.db and a "products" table automatically
the first time it's used — no manual setup required.
"""

import sqlite3
import pandas as pd
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
from src.logger import get_logger  # noqa: E402

logger = get_logger(__name__)


def get_connection():
    """
    Opens (and creates, if it doesn't exist) the SQLite database file at
    database/books.db, and returns a connection to it.
    """
    os.makedirs(config.DATABASE_DIR, exist_ok=True)
    return sqlite3.connect(config.DATABASE_PATH)


def save_dataframe(df, table_name):
    """
    Saves a Pandas DataFrame into the SQLite database as a table.
    The table is created automatically if it doesn't exist, and fully
    replaced if it does (if_exists="replace") — this keeps the database
    in sync with the latest CSV each time the pipeline runs.

    Args:
        df (pd.DataFrame): the data to save.
        table_name (str): name of the SQLite table, e.g. "products"
                           or "products_cleaned".
    """
    try:
        conn = get_connection()
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        conn.close()
        logger.info(f"Saved {len(df)} rows to SQLite table '{table_name}' at {config.DATABASE_PATH}")
    except Exception as e:
        logger.error(f"Failed to save data to SQLite table '{table_name}': {e}")
        raise


def load_dataframe(table_name):
    """
    Loads a table from the SQLite database back into a Pandas DataFrame.
    Useful for analysis.py, or for verifying what was saved.
    """
    try:
        conn = get_connection()
        df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
        conn.close()
        return df
    except Exception as e:
        logger.error(f"Failed to load table '{table_name}' from SQLite: {e}")
        raise
