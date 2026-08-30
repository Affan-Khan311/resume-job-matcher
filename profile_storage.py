"""
Profile Storage: User ki LinkedIn-jaisi profile handle karta hai -
personal info, skills, work experience, aur education.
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
    """Profile-related tables create karta hai agar exist nahi karti."""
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


# ---------------- Profile (basic info + skills) ----------------

def get_profile(user_id: int) -> dict:
    """User ki profile fetch karta hai. Agar exist nahi karti, default empty return karta hai."""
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
    """Profile ko insert ya update karta hai (upsert)."""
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
    """Naya experience entry add karta hai. Returns naye entry ki id."""
    init_profile_db()
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO experience (user_id, title, company, start_date, end_date, is_current, description)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, title, company, start_date, end_date if not is_current else None, int(is_current), description))
        return cursor.lastrowid


def get_experience(user_id: int) -> list:
    """User ke saare experience entries, latest first."""
    init_profile_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM experience WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
    return [dict(row) for row in rows]


def delete_experience(experience_id: int, user_id: int) -> None:
    """Ek experience entry delete karta hai (sirf apne hi user_id ka)."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM experience WHERE id = ? AND user_id = ?", (experience_id, user_id)
        )


def get_current_experience(user_id: int) -> dict | None:
    """User ki abhi ki (is_current=1) job return karta hai, agar hai tou."""
    init_profile_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM experience WHERE user_id = ? AND is_current = 1 LIMIT 1",
            (user_id,),
        ).fetchone()
    return dict(row) if row else None


def mark_hired(user_id: int, title: str, company: str, start_date: str, description: str) -> int:
    """
    'I Got Hired' flow: agar user ki koi purani 'current' job hai, usay automatically
    close kar deta hai (is_current=0, end_date = nayi job ki start_date), phir nayi
    job ko current add kar deta hai. Isay hi 'experience automatically update hona' kaha tha.
    Returns: nayi experience entry ki id.
    """
    init_profile_db()
    with get_connection() as conn:
        # Purani current job(s) ko close karo
        conn.execute(
            "UPDATE experience SET is_current = 0, end_date = ? WHERE user_id = ? AND is_current = 1",
            (start_date, user_id),
        )
        # Nayi job add karo, current mark karke
        cursor = conn.execute("""
            INSERT INTO experience (user_id, title, company, start_date, end_date, is_current, description)
            VALUES (?, ?, ?, ?, NULL, 1, ?)
        """, (user_id, title, company, start_date, description))
        return cursor.lastrowid


def update_experience(experience_id: int, user_id: int, title: str, company: str,
                       start_date: str, end_date: str, is_current: bool, description: str) -> None:
    """Existing experience entry ko update karta hai (sirf apne hi user_id ka)."""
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
    """Naya education entry add karta hai."""
    init_profile_db()
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO education (user_id, degree, institute, start_year, end_year)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, degree, institute, start_year, end_year))
        return cursor.lastrowid


def get_education(user_id: int) -> list:
    """User ke saare education entries, latest first."""
    init_profile_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM education WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
    return [dict(row) for row in rows]


def delete_education(education_id: int, user_id: int) -> None:
    """Ek education entry delete karta hai (sirf apne hi user_id ka)."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM education WHERE id = ? AND user_id = ?", (education_id, user_id)
        )


def update_education(education_id: int, user_id: int, degree: str, institute: str,
                      start_year: str, end_year: str) -> None:
    """Existing education entry ko update karta hai (sirf apne hi user_id ka)."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute("""
            UPDATE education SET degree = ?, institute = ?, start_year = ?, end_year = ?
            WHERE id = ? AND user_id = ?
        """, (degree, institute, start_year, end_year, education_id, user_id))


# ---------------- Projects ----------------

def add_project(user_id: int, title: str, description: str, tech_stack: str) -> int:
    """Naya project entry add karta hai."""
    init_profile_db()
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO projects (user_id, title, description, tech_stack)
            VALUES (?, ?, ?, ?)
        """, (user_id, title, description, tech_stack))
        return cursor.lastrowid


def get_projects(user_id: int) -> list:
    """User ke saare projects, latest first."""
    init_profile_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM projects WHERE user_id = ? ORDER BY id DESC", (user_id,)
        ).fetchall()
    return [dict(row) for row in rows]


def delete_project(project_id: int, user_id: int) -> None:
    """Ek project entry delete karta hai (sirf apne hi user_id ka)."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM projects WHERE id = ? AND user_id = ?", (project_id, user_id)
        )


def update_project(project_id: int, user_id: int, title: str, description: str, tech_stack: str) -> None:
    """Existing project entry ko update karta hai (sirf apne hi user_id ka)."""
    init_profile_db()
    with get_connection() as conn:
        conn.execute("""
            UPDATE projects SET title = ?, description = ?, tech_stack = ?
            WHERE id = ? AND user_id = ?
        """, (title, description, tech_stack, project_id, user_id))


# ---------------- Profile → Resume-like text (job matching ke liye) ----------------

def profile_to_text(user_id: int) -> str:
    """
    Profile (skills + experience + education + projects) ko ek plain text mein
    convert karta hai, taake existing job_matcher aur ai_evaluator isay resume
    ki tarah use kar sakein.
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