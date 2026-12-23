
"""
Job Matcher: Compares resume text with the required skills for each job role
and returns the best matching jobs using keyword-based scoring.
"""
import re
from job_data import JOB_ROLES


def normalize_text(text: str) -> str:
    """Converts text to lowercase and removes extra spaces and unwanted symbols."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\+\#\.\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def find_matched_skills(resume_text: str, skills: list) -> list:
    """Identifies and returns the skills found in the resume text."""
    normalized_resume = normalize_text(resume_text)
    matched = []
    for skill in skills:
        skill_pattern = re.escape(skill.lower())
        if re.search(r"\b" + skill_pattern + r"\b", normalized_resume):
            matched.append(skill)
    return matched


def match_jobs(resume_text: str, top_n: int = 5, min_matched_skills: int = 2) -> list:
    """
    Compares the resume text with each available job role.
    Returns only jobs for which at least `min_matched_skills` skills match.
    This prevents false-positive job recommendations based on a single
    generic or coincidental keyword.

    Returns a list of dictionaries containing job title, match score,
    matched skills, and total required skills, sorted by score in descending order.
    """
    results = []
    for job_title, skills in JOB_ROLES.items():
        matched = find_matched_skills(resume_text, skills)
        if len(matched) < min_matched_skills:
            continue
        score = len(matched) / len(skills) * 100 if skills else 0
        results.append({
            "job": job_title,
            "score": round(score, 1),
            "matched_skills": matched,
            "total_skills": len(skills),
            "matched_count": len(matched),
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_n]
