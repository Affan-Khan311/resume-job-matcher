"""
Auth: User signup, login, aur password hashing handle karta hai.
"""
import sqlite3
import hashlib
import os
import re
from contextlib import contextmanager

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "database.db")


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_auth_db():
    """Users table create karta hai agar exist nahi karti."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def _hash_password(password: str, salt: str) -> str:
    """Password ko salt ke sath PBKDF2 (SHA-256, 100k iterations) se hash karta hai."""
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000
    ).hex()


def _is_valid_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))


def signup(username: str, email: str, password: str) -> tuple[bool, str]:
    """
    Naya user register karta hai.
    Returns: (success: bool, message: str)
    """
    init_auth_db()

    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3:
        return False, "Username kam se kam 3 characters ka hona chahiye."
    if not _is_valid_email(email):
        return False, "Valid email address daalein."
    if len(password) < 6:
        return False, "Password kam se kam 6 characters ka hona chahiye."

    salt = os.urandom(16).hex()
    password_hash = _hash_password(password, salt)

    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO users (username, email, password_hash, salt) VALUES (?, ?, ?, ?)",
                (username, email, password_hash, salt),
            )
        return True, "Account successfully ban gaya! Ab login karein."
    except sqlite3.IntegrityError:
        return False, "Ye username ya email pehle se registered hai."


def login(username_or_email: str, password: str) -> tuple[bool, str, dict | None]:
    """
    User ko authenticate karta hai.
    Returns: (success: bool, message: str, user_dict_or_None)
    """
    init_auth_db()
    identifier = username_or_email.strip().lower()

    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM users WHERE lower(username) = ? OR lower(email) = ?",
            (identifier, identifier),
        ).fetchone()

    if row is None:
        return False, "Account nahi mila. Username/email check karein.", None

    computed_hash = _hash_password(password, row["salt"])
    if computed_hash != row["password_hash"]:
        return False, "Ghalat password.", None

    user = {"id": row["id"], "username": row["username"], "email": row["email"]}
    return True, "Login successful!", user
