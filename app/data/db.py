import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
DB_PATH = PROJECT_ROOT / "DATA" / "intelligence_platform.db"


def connect_database():
    """Connect to SQLite database, creating the DATA directory if needed."""
    # Create the DATA directory BEFORE trying to connect
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Connect to the database
    conn = sqlite3.connect(str(DB_PATH))
    return conn