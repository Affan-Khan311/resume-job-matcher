
"""
Messaging: Allows connected users to exchange messages.
Security: Only connected users can send messages to each other.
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
    """Creates the messages table if it does not already exist."""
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
    Sends a message only if both users are connected.
    This security check ensures that only connected users can
    exchange messages with each other.
    """
    init_messages_db()

    if not content or not content.strip():
        return False, "Empty messages cannot be sent."

    status = get_connection_status(sender_id, receiver_id)
    if status != "connected":
        return False, "You can only send messages to your connections."

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO messages (sender_id, receiver_id, content) VALUES (?, ?, ?)",
            (sender_id, receiver_id, content.strip()),
        )
    return True, "Message sent successfully."


def get_conversation(user_id: int, other_user_id: int) -> list:
    """Retrieves all messages exchanged between two users, ordered from oldest to newest."""
    init_messages_db()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM messages
            WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)
            ORDER BY id ASC
        """, (user_id, other_user_id, other_user_id, user_id)).fetchall()
    return [dict(row) for row in rows]
