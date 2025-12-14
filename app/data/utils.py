import streamlit as st
import sqlite3
from pathlib import Path


@st.cache_resource
def get_db_conn():
    """Create and return a cached database connection."""
    # Get absolute path to database
    base_dir = Path(__file__).parent.parent
    db_path = base_dir / "DATA" / "intelligence_platform.db"

    # Create DATA directory if it doesn't exist
    db_path.parent.mkdir(exist_ok=True)

    # Connect to database
    conn = sqlite3.connect(str(db_path), check_same_thread=False)

    # Create users table if it doesn't exist
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()

    return conn