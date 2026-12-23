
"""
AI Evaluator: Uses the Groq API (free tier) to evaluate resumes
from an HR perspective and provide a score out of 10 along with
detailed feedback.

A free Groq API key is available at:
https://console.groq.com/keys

Registration is free and does not require a credit card.
"""
import json
from datetime import date
import requests

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"

EVALUATION_PROMPT = """Tum ek experienced HR recruiter ho. Aaj ki date {today} hai — is hisaab se resume ki dates ko judge karo (koi bhi date {today} se pehle ya {today} ke qareeb 'future' ya 'unrealistic' nahi hai, sirf agar date {today} se saaf tor par aage ho tab flag karo).

Neeche diye gaye resume ko in criteria par evaluate karo:

1. Relevant Experience - job-related past work
2. Skills - practical/specific skills vs generic buzzwords
3. Achievements - quantified results (numbers, %, concrete outcomes)
4. Career Consistency - job durations, unexplained gaps
5. Projects/Practical Work - especially important for fresh candidates
6. Responsibility Clarity - clear description of what candidate actually did
7. Professional Presentation - clarity, structure, no errors
8. Career Progression - growth in titles/responsibilities over time

Resume:
---
{resume_text}
---

Sirf JSON format mein respond karo, koi extra text nahi, is exact structure ke sath:
{{
  "overall_score": <number 0-10, one decimal>,
  "criteria_scores": {{
    "relevant_experience": <0-10>,
    "skills": <0-10>,
    "achievements": <0-10>,
    "career_consistency": <0-10>,
    "projects": <0-10>,
    "responsibility_clarity": <0-10>,
    "presentation": <0-10>,
    "career_progression": <0-10>
  }},
  "strengths": ["point 1", "point 2", "point 3"],
  "weaknesses": ["point 1", "point 2", "point 3"],
  "improvement_suggestions": ["suggestion 1", "suggestion 2", "suggestion 3"],
  "summary": "2-3 sentence overall HR verdict"
}}
"""


def evaluate_resume_ai(resume_text: str, api_key: str) -> dict:
    """
    Evaluates a resume from an HR perspective using the Groq API
    (GPT-OSS 120B).

    Returns:
        dict: Contains the overall score, criteria breakdown, strengths,
        weaknesses, and improvement suggestions.

    Raises:
        Exception: If the API request fails.
    """
    today_str = date.today().strftime("%B %d, %Y")
    prompt = EVALUATION_PROMPT.format(today=today_str, resume_text=resume_text[:6000])

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
    }

    response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)

    if response.status_code == 401:
        raise ValueError("Invalid Groq API key. Sahi key daalo (console.groq.com se).")
    if response.status_code == 429:
        raise ValueError("Rate limit exceeded. Thodi der baad try karo (free tier limit).")
    response.raise_for_status()

    data = response.json()
    content = data["choices"][0]["message"]["content"]
    result = json.loads(content)
    return result
