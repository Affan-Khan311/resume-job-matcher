"""
Messaging: Connected users aapas mein messages bhej sakte hain.
Security: sirf 'connected' users hi ek dusre ko message kar sakte hain.
"""
import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager
from connections import get_connection_status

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


def init_messages_db():
    """Messages table create karta hai agar exist nahi karti."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                sent_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (sender_id) REFERENCES users (id),
                FOREIGN KEY (receiver_id) REFERENCES users (id)
            )
        """)


def send_message(sender_id: int, receiver_id: int, content: str) -> tuple[bool, str]:
    """
    Message bhejta hai — lekin sirf agar dono users 'connected' hain.
    Ye security check hai taake sirf connections hi aapas mein chat kar sakein.
    """
    init_messages_db()

    if not content or not content.strip():
        return False, "Khali message nahi bheja ja sakta."

    status = get_connection_status(sender_id, receiver_id)
    if status != "connected":
        return False, "Sirf apne connections ko hi message bhej sakte hain."

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO messages (sender_id, receiver_id, content) VALUES (?, ?, ?)",
            (sender_id, receiver_id, content.strip()),
        )
    return True, "Message bhej diya."


def get_conversation(user_id: int, other_user_id: int) -> list:
    """Do users ke beech ke saare messages, purane se naye order mein."""
    init_messages_db()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM messages
            WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)
            ORDER BY id ASC
        """, (user_id, other_user_id, other_user_id, user_id)).fetchall()
    return [dict(row) for row in rows]
