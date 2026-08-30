"""
Job Matcher: Resume text ko har job role ke required skills se compare karta hai
aur best matching jobs return karta hai (keyword-based scoring).
"""
import re
from job_data import JOB_ROLES


def normalize_text(text: str) -> str:
    """Text ko lowercase kar ke extra spaces/symbols clean karta hai."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\+\#\.\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text


def find_matched_skills(resume_text: str, skills: list) -> list:
    """Resume text mein se konsi skills mojood hain, wo list karta hai."""
    normalized_resume = normalize_text(resume_text)
    matched = []
    for skill in skills:
        skill_pattern = re.escape(skill.lower())
        if re.search(r"\b" + skill_pattern + r"\b", normalized_resume):
            matched.append(skill)
    return matched


def match_jobs(resume_text: str, top_n: int = 5, min_matched_skills: int = 2) -> list:
    """
    Resume text ko har job role se compare karta hai.
    Sirf wo jobs return karta hai jinke kam se kam `min_matched_skills`
    skills match hui hon (taake ek generic/coincidental keyword akela
    false-positive job suggest na kare).
    Returns: list of dicts [{job, score, matched_skills, total_skills}, ...]
    sorted by score (descending).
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