"""
Connections: LinkedIn-jaisa Connect feature.
User A, User B ko connection request bhejta hai. User B accept/reject kar sakta hai.
Accept hone par dono 'connected' ho jate hain (bidirectional).
"""
import sqlite3
import os
from datetime import datetime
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


def init_connections_db():
    """Connections table create karta hai agar exist nahi karti."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS connections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requester_id INTEGER NOT NULL,
                receiver_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(requester_id, receiver_id),
                FOREIGN KEY (requester_id) REFERENCES users (id),
                FOREIGN KEY (receiver_id) REFERENCES users (id)
            )
        """)


def list_other_users(current_user_id: int) -> list:
    """
    Saare users list karta hai (apne aap ko chhod kar), taake unhe connect
    karne ke liye dikhaya ja sake. Basic profile info bhi saath deta hai.
    """
    init_connections_db()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT u.id, u.username, p.full_name, p.headline
            FROM users u
            LEFT JOIN profiles p ON u.id = p.user_id
            WHERE u.id != ?
            ORDER BY u.id DESC
        """, (current_user_id,)).fetchall()
    return [dict(row) for row in rows]


def get_connection_status(user_id: int, other_user_id: int) -> str:
    """
    Do users ke beech connection ka status batata hai:
    'none', 'pending_sent' (maine bheja), 'pending_received' (mujhe mila), 'connected'
    """
    init_connections_db()
    with get_connection() as conn:
        row = conn.execute("""
            SELECT * FROM connections
            WHERE (requester_id = ? AND receiver_id = ?) OR (requester_id = ? AND receiver_id = ?)
        """, (user_id, other_user_id, other_user_id, user_id)).fetchone()

    if row is None:
        return "none"
    if row["status"] == "accepted":
        return "connected"
    if row["requester_id"] == user_id:
        return "pending_sent"
    return "pending_received"


def send_connection_request(requester_id: int, receiver_id: int) -> tuple[bool, str]:
    """Naya connection request bhejta hai. Duplicate/self-request ko rok deta hai."""
    init_connections_db()
    if requester_id == receiver_id:
        return False, "Khud ko connect nahi kar sakte."

    status = get_connection_status(requester_id, receiver_id)
    if status != "none":
        return False, "Pehle se hi connection ya request maujood hai."

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO connections (requester_id, receiver_id, status) VALUES (?, ?, 'pending')",
            (requester_id, receiver_id),
        )
    return True, "Connection request bhej di gayi!"


def respond_to_request(receiver_id: int, requester_id: int, accept: bool) -> None:
    """
    Receiver ek pending request ko accept ya reject karta hai.
    Reject hone par request delete ho jati hai (dobara bheji ja sakti hai).
    """
    init_connections_db()
    with get_connection() as conn:
        if accept:
            conn.execute("""
                UPDATE connections SET status = 'accepted'
                WHERE requester_id = ? AND receiver_id = ? AND status = 'pending'
            """, (requester_id, receiver_id))
        else:
            conn.execute("""
                DELETE FROM connections
                WHERE requester_id = ? AND receiver_id = ? AND status = 'pending'
            """, (requester_id, receiver_id))


def remove_connection(user_id: int, other_user_id: int) -> None:
    """Existing connection ko remove karta hai (dono directions check karta hai)."""
    init_connections_db()
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM connections
            WHERE (requester_id = ? AND receiver_id = ?) OR (requester_id = ? AND receiver_id = ?)
        """, (user_id, other_user_id, other_user_id, user_id))


def get_pending_received_requests(user_id: int) -> list:
    """Wo requests jo is user ko mili hain aur abhi tak accept/reject nahi hui."""
    init_connections_db()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT c.id as connection_id, u.id as user_id, u.username, p.full_name, p.headline
            FROM connections c
            JOIN users u ON u.id = c.requester_id
            LEFT JOIN profiles p ON p.user_id = u.id
            WHERE c.receiver_id = ? AND c.status = 'pending'
            ORDER BY c.id DESC
        """, (user_id,)).fetchall()
    return [dict(row) for row in rows]


def get_my_connections(user_id: int) -> list:
    """User ke saare accepted connections (dono directions se)."""
    init_connections_db()
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT u.id as user_id, u.username, p.full_name, p.headline
            FROM connections c
            JOIN users u ON u.id = (
                CASE WHEN c.requester_id = ? THEN c.receiver_id ELSE c.requester_id END
            )
            LEFT JOIN profiles p ON p.user_id = u.id
            WHERE (c.requester_id = ? OR c.receiver_id = ?) AND c.status = 'accepted'
            ORDER BY u.id DESC
        """, (user_id, user_id, user_id)).fetchall()
    return [dict(row) for row in rows]
