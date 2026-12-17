import logging

from app.services.ai.provider import AIProvider
from app.services.ai.scoring import calculate_scores

logger = logging.getLogger(__name__)

STATUS_MATCHED = {"strong", "partial"}


def run_analysis(provider: AIProvider, resume_text: str, job_description: str) -> dict:
    """Ask the AI for evidence, calculate the score ourselves, return the v2 result."""
    analysis = provider.analyze(resume_text, job_description)
    scores = calculate_scores(analysis)

    matched = [r.name for r in analysis.requirements if r.status in STATUS_MATCHED]
    missing = [r.name for r in analysis.requirements if r.status not in STATUS_MATCHED]

    logger.info(
        "analysis done: score=%s requirements=%s",
        scores["match_score"],
        len(analysis.requirements),
    )

    return {
        "analysis_version": 2,
        "match_score": scores["match_score"],
        "label": scores["label"],
        "summary": analysis.summary.model_dump(),
        "category_scores": scores["category_scores"],
        "requirements": [r.model_dump() for r in analysis.requirements],
        "keywords": {
            "total": len(matched) + len(missing),
            "matched_count": len(matched),
            "matched": matched,
            "missing": missing,
        },
        "skills": analysis.skills,
        "strengths": analysis.strengths,
        "improvements": analysis.improvements,
        "recommendations": [r.model_dump() for r in analysis.recommendations],
        "project_recommendations": [r.model_dump() for r in analysis.project_recommendations],
        "resume_writing_improvements": [
            r.model_dump() for r in analysis.resume_writing_improvements
        ],
    }