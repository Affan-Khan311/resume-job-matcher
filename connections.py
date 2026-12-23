
"""
Connections: A LinkedIn-style connection feature.
User A sends a connection request to User B. User B can accept or reject it.
Once accepted, both users become connected (bidirectionally).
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
    """Creates the connections table if it does not already exist."""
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
    Retrieves all users except the current user so they can be displayed
    as potential connections. Also includes basic profile information.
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
    Returns the connection status between two users:
    'none', 'pending_sent' (request sent by the current user),
    'pending_received' (request received by the current user), or 'connected'.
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
    """Sends a new connection request and prevents duplicate or self-requests."""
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
    Allows the receiver to accept or reject a pending connection request.
    If rejected, the request is deleted and can be sent again later.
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
    """Removes an existing connection by checking both directions."""
    init_connections_db()
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM connections
            WHERE (requester_id = ? AND receiver_id = ?) OR (requester_id = ? AND receiver_id = ?)
        """, (user_id, other_user_id, other_user_id, user_id))


def get_pending_received_requests(user_id: int) -> list:
    """Retrieves connection requests received by the user that are still pending."""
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
    """Retrieves all accepted connections of the user from both directions."""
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
