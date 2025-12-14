import hashlib
from app.utils import get_db_conn

def hash_password(password):
    """Hash a password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def register_user(username, password, role="user"):
    """Register a new user in the database."""
    conn = get_db_conn()
    cursor = conn.cursor()

    try:
        hashed_pw = hash_password(password)
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (username, hashed_pw, role)
        )
        conn.commit()
        return True
    except Exception as e:
        print(f"Registration error: {e}")
        return False


def login_user(username, password):
    """Verify user credentials and return (success, role) tuple."""
    conn = get_db_conn()
    cursor = conn.cursor()

    try:
        hashed_pw = hash_password(password)
        cursor.execute(
            "SELECT role FROM users WHERE username = ? AND password = ?",
            (username, hashed_pw)
        )
        result = cursor.fetchone()

        if result:
            return (True, result[0])  # (success, role)
        else:
            return (False, None)
    except Exception as e:
        print(f"Login error: {e}")
        return (False, None)


def user_exists(username):
    """Check if a username already exists."""
    conn = get_db_conn()
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT 1 FROM users WHERE username = ?", (username,))
        return cursor.fetchone() is not None
    except Exception as e:
        print(f"User check error: {e}")
        return False