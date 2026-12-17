from app.services.ai.schemas import AIAnalysis

IMPORTANCE_WEIGHT = {"required": 3, "preferred": 2, "nice_to_have": 1}
STATUS_CREDIT = {"strong": 1.0, "partial": 0.6, "related": 0.25, "missing": 0.0}
EVIDENCE_FACTOR = {"experience": 1.0, "project": 0.9, "skills_list": 0.5, "none": 0.0}

CATEGORY_WEIGHTS = [
    ("technical_skills", "Technical Skills", 30),
    ("experience", "Relevant Experience", 20),
    ("projects", "Project Relevance", 20),
    ("responsibilities", "Responsibilities Match", 10),
    ("education", "Education and Qualifications", 10),
    ("alignment", "Overall Role Alignment", 10),
]


def requirement_credit(status: str, evidence_level: str) -> float:
    if status == "missing":
        return 0.0
    return STATUS_CREDIT[status] * EVIDENCE_FACTOR[evidence_level]


def technical_skills_score(analysis: AIAnalysis) -> int:
    total = earned = 0.0
    for req in analysis.requirements:
        weight = IMPORTANCE_WEIGHT[req.importance]
        total += weight
        earned += weight * requirement_credit(req.status, req.evidence_level)
    return round(earned / total * 100) if total else 0


def label_for(score: int) -> str:
    if score >= 85:
        return "Strong Match"
    if score >= 70:
        return "Good Match"
    if score >= 50:
        return "Fair Match"
    return "Low Match"


def calculate_scores(analysis: AIAnalysis) -> dict:
    ratings = analysis.category_ratings
    values = {
        "technical_skills": technical_skills_score(analysis),
        "experience": ratings.experience,
        "projects": ratings.projects,
        "responsibilities": ratings.responsibilities,
        "education": ratings.education,
        "alignment": ratings.alignment,
    }

    category_scores = [
        {"key": key, "label": label, "score": values[key], "weight": weight}
        for key, label, weight in CATEGORY_WEIGHTS
    ]
    total_weight = sum(w for _, _, w in CATEGORY_WEIGHTS)
    final = round(sum(c["score"] * c["weight"] for c in category_scores) / total_weight)

    return {
        "match_score": final,
        "label": label_for(final),
        "category_scores": category_scores,
    }