from app.services.ai.schemas import AIAnalysis
from app.services.ai.scoring import calculate_scores, label_for, requirement_credit


def make_analysis(requirements, ratings=None):
    ratings = ratings or {
        "experience": 50, "projects": 50, "responsibilities": 50,
        "education": 50, "alignment": 50,
    }
    return AIAnalysis.model_validate({
        "summary": {"assessment": "x", "suitability": "x",
                    "strongest_areas": [], "biggest_gaps": []},
        "requirements": requirements,
        "category_ratings": ratings,
        "skills": [], "strengths": [], "improvements": [],
        "recommendations": [], "project_recommendations": [],
        "resume_writing_improvements": [],
    })


def req(name, importance, status, level):
    return {"name": name, "importance": importance, "status": status,
            "evidence_level": level, "evidence": "", "explanation": ""}


def test_skills_list_gets_less_credit_than_project():
    assert requirement_credit("strong", "skills_list") < requirement_credit("strong", "project")
    assert requirement_credit("strong", "project") < requirement_credit("strong", "experience")


def test_missing_gets_zero():
    assert requirement_credit("missing", "experience") == 0.0


def test_keyword_stuffing_scores_lower_than_real_project():
    stuffed = make_analysis([req("Python", "required", "strong", "skills_list")])
    real = make_analysis([req("Python", "required", "strong", "project")])
    assert calculate_scores(stuffed)["match_score"] < calculate_scores(real)["match_score"]


def test_all_missing_requirements_give_low_score():
    a = make_analysis(
        [req("Python", "required", "missing", "none")],
        {"experience": 0, "projects": 0, "responsibilities": 0, "education": 0, "alignment": 0},
    )
    result = calculate_scores(a)
    assert result["match_score"] == 0
    assert result["label"] == "Low Match"


def test_score_is_consistent():
    a = make_analysis([req("Python", "required", "strong", "project")])
    assert calculate_scores(a) == calculate_scores(a)


def test_required_counts_more_than_nice_to_have():
    missing_required = make_analysis([
        req("A", "required", "missing", "none"),
        req("B", "nice_to_have", "strong", "project"),
    ])
    missing_optional = make_analysis([
        req("A", "required", "strong", "project"),
        req("B", "nice_to_have", "missing", "none"),
    ])
    assert (calculate_scores(missing_required)["match_score"]
            < calculate_scores(missing_optional)["match_score"])


def test_category_scores_have_six_items_and_weights_sum_100():
    result = calculate_scores(make_analysis([req("A", "required", "strong", "project")]))
    assert len(result["category_scores"]) == 6
    assert sum(c["weight"] for c in result["category_scores"]) == 100


def test_label_thresholds():
    assert label_for(85) == "Strong Match"
    assert label_for(70) == "Good Match"
    assert label_for(50) == "Fair Match"
    assert label_for(49) == "Low Match"