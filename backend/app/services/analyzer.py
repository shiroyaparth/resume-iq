import re

KNOWN_SKILLS = [
    "Python", "FastAPI", "Flask", "Django", "REST API", "SQL", "PostgreSQL",
    "MySQL", "MongoDB", "Git", "Docker", "Kubernetes", "AWS", "Azure",
    "CI/CD", "Testing", "JavaScript", "React", "Node.js", "Redis",
    "Problem Solving", "Software Development",
]


def _contains(text: str, keyword: str) -> bool:
    pattern = r"(?<![A-Za-z0-9])" + re.escape(keyword) + r"(?![A-Za-z0-9])"
    return re.search(pattern, text, re.IGNORECASE) is not None


def analyze(resume_text: str, job_description: str) -> dict:
    wanted = [k for k in KNOWN_SKILLS if _contains(job_description, k)]
    matched = [k for k in wanted if _contains(resume_text, k)]
    missing = [k for k in wanted if k not in matched]

    score = round(len(matched) / len(wanted) * 100) if wanted else 0
    label = (
        "Strong Match" if score >= 85
        else "Good Match" if score >= 70
        else "Fair Match" if score >= 50
        else "Low Match"
    )

    return {
        "match_score": score,
        "label": label,
        "keywords": {
            "total": len(wanted),
            "matched_count": len(matched),
            "matched": matched,
            "missing": missing,
        },
        "skills": matched,
        "strengths": [
            f"Resume covers {len(matched)} of {len(wanted)} required skills."
        ],
        "improvements": [
            f"Add experience with {k} if you have it." for k in missing[:3]
        ],
        "recommendations": [
            {
                "title": "Include relevant keywords",
                "description": "Use missing job terms where they honestly reflect your experience.",
            },
            {
                "title": "Improve project descriptions",
                "description": "Explain your contribution, tools used, and outcomes.",
            },
        ],
    }