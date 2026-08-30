"""
Storage: SQLite database use karke resumes aur unka extracted data save karta hai.
Har record ek logged-in user (user_id) se linked hota hai.
"""
import sqlite3
import os
import json
from datetime import datetime
from contextlib import contextmanager

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "database.db")
RESUMES_DIR = os.path.join(BASE_DIR, "data", "resumes")

os.makedirs(RESUMES_DIR, exist_ok=True)


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Table create karta hai agar exist nahi karti."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                original_filename TEXT NOT NULL,
                saved_filename TEXT NOT NULL,
                uploaded_at TEXT NOT NULL,
                resume_text_preview TEXT,
                top_matches TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)


def save_resume_record(user_id: int, name: str, file_bytes: bytes, resume_text: str, top_matches: list) -> dict:
    """
    Ek resume ka record save karta hai (logged-in user ke sath linked):
    - Original file disk par (data/resumes/)
    - Metadata database mein
    """
    init_db()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = "".join(c for c in name if c.isalnum() or c in (" ", "_", "-")).strip()
    saved_filename = f"{timestamp}_{safe_name}"

    file_path = os.path.join(RESUMES_DIR, saved_filename)
    with open(file_path, "wb") as f:
        f.write(file_bytes)

    uploaded_at = datetime.now().isoformat()
    top_matches_json = json.dumps(top_matches, ensure_ascii=False)

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO resumes (user_id, original_filename, saved_filename, uploaded_at, resume_text_preview, top_matches)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, name, saved_filename, uploaded_at, resume_text[:500], top_matches_json),
        )
        record_id = cursor.lastrowid

    return {
        "id": record_id,
        "user_id": user_id,
        "original_filename": name,
        "saved_filename": saved_filename,
        "uploaded_at": uploaded_at,
        "resume_text_preview": resume_text[:500],
        "top_matches": top_matches,
    }


def load_records(user_id: int) -> list:
    """Sirf isi user ke saved records load karta hai (latest first)."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM resumes WHERE user_id = ? ORDER BY id DESC",
            (user_id,),
        ).fetchall()

    records = []
    for row in rows:
        records.append({
            "id": row["id"],
            "original_filename": row["original_filename"],
            "saved_filename": row["saved_filename"],
            "uploaded_at": row["uploaded_at"],
            "resume_text_preview": row["resume_text_preview"],
            "top_matches": json.loads(row["top_matches"]) if row["top_matches"] else [],
        })
    return records