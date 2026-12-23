
"""
Profile Storage: Manages LinkedIn-style user profiles, including
personal information, skills, work experience, and education.
"""
import sqlite3
import os
import json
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


def init_profile_db():
    """Creates profile-related tables if they do not already exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                user_id INTEGER PRIMARY KEY,
                full_name TEXT,
                headline TEXT,
                summary TEXT,
                phone TEXT,
                location TEXT,
                skills TEXT DEFAULT '[]',
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS experience (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                start_date TEXT,
                end_date TEXT,
                is_current INTEGER DEFAULT 0,
                description TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS education (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                degree TEXT NOT NULL,
                institute TEXT NOT NULL,
                start_year TEXT,
                end_year TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                tech_stack TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)


# ---------------- Profile (Basic Information + Skills) ----------------

def get_profile(user_id: int) -> dict:
    """Retrieves the user's profile or returns an empty default profile if none exists."""
    init_profile_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM profiles WHERE user_id = ?", (user_id,)
        ).fetchone()

    if row is None:
        return {
            "user_id": user_id, "full_name": "", "headline": "", "summary": "",
            "phone": "", "location": "", "skills": [],
        }

    return {
        "user_id": row["user_id"],
        "full_name": row["full_name"] or "",
        "headline": row["headline"] or "",
        "summary": row["summary"] or "",
        "phone": row["phone"] or "",
        "location": row["location"] or "",
        "skills": json.loads(row["skills"]) if row["skills"] else [],
    }


def save_profile(user_id: int, full_name: str, headline: str, summary: str,
                  phone: str, location: str, skills: list) -> None:
    """Inserts a new profile or updates an existing one (upsert)."""
    init_profile_db()
    skills_json = json.dumps(skills, ensure_ascii=False)
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO profiles (user_id, full_name, headline, summary, phone, location, skills)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                full_name=excluded.full_name, headline=excluded.headline,
                summary=excluded.summary, phone=excluded.phone,
                location=excluded.location, skills=excluded.skills
        """, (user_id, full_name, headline, summary, phone, location, skills_json))


# ---------------- Experience ----------------

def add_experience(user_id: int, title: str, company: str, start_date: str,
                    end_date: str, is_current: bool, description: str) -> int:
    """Adds a new work experience entry and returns its ID."""
    init_profile_db()
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO experience (user_id, title, company, start_date, end_date, is_current, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, title, company, start_date, end_date if not is_current else None, int(is_current), description))
        return cursor.lastrowid


def get_experience(user_id: int) -> list:
    """Retrieves all work experience entries for the user, ordered by newest first."""
    init_profile_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM experience WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
    return [dict(row) for row in rows]


def delete_experience(experience_id: int, user_id: int) -> None:
    """Deletes a work experience entry belonging to the specified user."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM experience WHERE id = ? AND user_id = ?", (experience_id, user_id)
        )


def get_current_experience(user_id: int) -> dict | None:
    """Returns the user's current job (is_current=1), if one exists."""
    init_profile_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM experience WHERE user_id = ? AND is_current = 1 LIMIT 1",
            (user_id,),
        ).fetchone()
    return dict(row) if row else None


def mark_hired(user_id: int, title: str, company: str, start_date: str, description: str) -> int:
    """
    Handles the 'I Got Hired' workflow:
    If the user has an existing current job, it automatically closes that entry
    by setting is_current=0 and using the new job's start date as the end date.
    It then adds the new job as the current position.
    Returns the ID of the newly created experience entry.
    """
    init_profile_db()
    with get_connection() as conn:
        # Close any previous current job entries.
        conn.execute(
            "UPDATE experience SET is_current = 0, end_date = ? WHERE user_id = ? AND is_current = 1",
            (start_date, user_id),
        )
        # Add the new job and mark it as the current position.
        cursor = conn.execute("""
            INSERT INTO experience (user_id, title, company, start_date, end_date, is_current, description)
            VALUES (?, ?, ?, ?, NULL, 1, ?)
        """, (user_id, title, company, start_date, description))
        return cursor.lastrowid


def update_experience(experience_id: int, user_id: int, title: str, company: str,
                       start_date: str, end_date: str, is_current: bool, description: str) -> None:
    """Updates an existing work experience entry belonging to the specified user."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute("""
            UPDATE experience
            SET title = ?, company = ?, start_date = ?, end_date = ?, is_current = ?, description = ?
            WHERE id = ? AND user_id = ?
        """, (title, company, start_date, end_date if not is_current else None,
              int(is_current), description, experience_id, user_id))


# ---------------- Education ----------------

def add_education(user_id: int, degree: str, institute: str, start_year: str, end_year: str) -> int:
    """Adds a new education entry."""
    init_profile_db()
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO education (user_id, degree, institute, start_year, end_year)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, degree, institute, start_year, end_year))
        return cursor.lastrowid


def get_education(user_id: int) -> list:
    """Retrieves all education entries for the user, ordered by newest first."""
    init_profile_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM education WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
    return [dict(row) for row in rows]


def delete_education(education_id: int, user_id: int) -> None:
    """Deletes an education entry belonging to the specified user."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM education WHERE id = ? AND user_id = ?", (education_id, user_id)
        )


def update_education(education_id: int, user_id: int, degree: str, institute: str,
                      start_year: str, end_year: str) -> None:
    """Updates an existing education entry belonging to the specified user."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute("""
            UPDATE education SET degree = ?, institute = ?, start_year = ?, end_year = ?
            WHERE id = ? AND user_id = ?
        """, (degree, institute, start_year, end_year, education_id, user_id))


# ---------------- Projects ----------------

def add_project(user_id: int, title: str, description: str, tech_stack: str) -> int:
    """Adds a new project entry."""
    init_profile_db()
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO projects (user_id, title, description, tech_stack)
            VALUES (?, ?, ?, ?)
        """, (user_id, title, description, tech_stack))
        return cursor.lastrowid


def get_projects(user_id: int) -> list:
    """Retrieves all projects for the user, ordered by newest first."""
    init_profile_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM projects WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
    return [dict(row) for row in rows]


def delete_project(project_id: int, user_id: int) -> None:
    """Deletes a project entry belonging to the specified user."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM projects WHERE id = ? AND user_id = ?", (project_id, user_id)
        )


def update_project(project_id: int, user_id: int, title: str, description: str, tech_stack: str) -> None:
    """Updates an existing project entry belonging to the specified user."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute("""
            UPDATE projects SET title = ?, description = ?, tech_stack = ?
            WHERE id = ? AND user_id = ?
        """, (title, description, tech_stack, project_id, user_id))


# ---------------- Profile to Resume-Like Text (For Job Matching) ----------------

def profile_to_text(user_id: int) -> str:
    """
    Converts the user's profile information, including skills, experience,
    education, and projects, into plain text so the existing job_matcher
    and ai_evaluator modules can process it like a resume.
    """
    profile = get_profile(user_id)
    experience = get_experience(user_id)
    education = get_education(user_id)
    projects = get_projects(user_id)

    parts = []
    if profile["full_name"]:
        parts.append(profile["full_name"])
    if profile["headline"]:
        parts.append(profile["headline"])
    if profile["summary"]:
        parts.append(profile["summary"])
    if profile["skills"]:
        parts.append("Skills: " + ", ".join(profile["skills"]))

    for exp in experience:
        end = "Present" if exp["is_current"] else (exp["end_date"] or "")
        parts.append(
            f"{exp['title']} at {exp['company']} ({exp['start_date']} - {end}). {exp['description'] or ''}"
        )

    if projects:
        parts.append("Projects:")
        for proj in projects:
            tech = f" (Tech: {proj['tech_stack']})" if proj["tech_stack"] else ""
            parts.append(f"- {proj['title']}{tech}: {proj['description'] or ''}")

    for edu in education:
        parts.append(f"{edu['degree']}, {edu['institute']} ({edu['start_year']} - {edu['end_year']})")

    return "\n".join(parts)
