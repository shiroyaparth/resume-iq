from app.services.analyzer import analyze


def test_analyze_matches_and_missing():
    resume = "I know Python, SQL and Git. I also use GitHub."
    jd = "Looking for Python, SQL, Docker and AWS."

    result = analyze(resume, jd)

    assert result["keywords"]["matched"] == ["Python", "SQL"]
    assert result["keywords"]["missing"] == ["Docker", "AWS"]
    assert result["keywords"]["total"] == 4
    assert result["match_score"] == 50
    assert result["label"] == "Fair Match"


def test_analyze_git_does_not_match_github():
    result = analyze("I use GitHub daily.", "Need Git experience.")

    assert result["keywords"]["matched"] == []
    assert result["keywords"]["missing"] == ["Git"]


def test_analyze_no_known_skills_in_job_description():
    result = analyze("Python developer", "We need a friendly person.")

    assert result["match_score"] == 0
    assert result["keywords"]["total"] == 0