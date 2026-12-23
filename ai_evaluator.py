
"""
AI Evaluator: Uses the Groq API (free tier) to evaluate resumes
from an HR recruiter's perspective, providing a score out of 10
along with detailed feedback.

Get a free Groq API key here: https://console.groq.com/keys
(Sign-up is free and does not require a credit card.)
"""

import json
from datetime import date
import requests

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"

EVALUATION_PROMPT = """You are an experienced HR recruiter. Today's date is {today}.
Evaluate resume dates based on this date. No date before or close to {today}
should be flagged as "future" or "unrealistic". Only flag dates that are
clearly later than {today}.

Evaluate the following resume using these criteria:

1. Relevant Experience - Previous work experience related to the target job.
2. Skills - Practical and specific skills rather than generic buzzwords.
3. Achievements - Measurable results, including numbers, percentages, and
   concrete outcomes.
4. Career Consistency - Employment durations and unexplained career gaps.
5. Projects/Practical Work - Practical projects and hands-on experience,
   especially important for entry-level candidates and fresh graduates.
6. Responsibility Clarity - How clearly the candidate explains their actual
   roles, contributions, and responsibilities.
7. Professional Presentation - Resume clarity, structure, formatting, and
   absence of errors.
8. Career Progression - Growth in job titles, responsibilities, and
   professional experience over time.

Resume:
---
{resume_text}
---

Respond ONLY in valid JSON format. Do not include any additional text.
Use exactly the following structure:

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
  "summary": "A 2-3 sentence overall HR assessment of the candidate."
}}
"""


def evaluate_resume_ai(resume_text: str, api_key: str) -> dict:
    """
    Evaluates a resume from an HR perspective using the Groq API
    (GPT-OSS 120B).

    Returns:
        dict: Evaluation results containing the overall score,
        criteria breakdown, strengths, weaknesses, and suggestions.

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
        raise ValueError("Invalid Groq API key. Please provide a valid key from console.groq.com.")
    if response.status_code == 429:
        raise ValueError("Rate limit exceeded. Please try again later (free-tier limit).")
    response.raise_for_status()

    data = response.json()
    content = data["choices"][0]["message"]["content"]
    result = json.loads(content)
    return result
