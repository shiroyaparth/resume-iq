import json
from types import SimpleNamespace

import pytest

from app.services.ai.anthropic_provider import AnthropicProvider
from app.services.ai.provider import AIProviderError

VALID = {
    "summary": {
        "assessment": "Good fit.",
        "suitability": "Junior role.",
        "strongest_areas": ["APIs"],
        "biggest_gaps": ["Cloud"],
    },
    "requirements": [
        {
            "name": "Python",
            "importance": "required",
            "status": "strong",
            "evidence_level": "project",
            "evidence": "Built FastAPI app",
            "explanation": "Shown in a project.",
        }
    ],
    "category_ratings": {
        "experience": 40,
        "projects": 80,
        "responsibilities": 60,
        "education": 70,
        "alignment": 65,
    },
    "skills": ["Python"],
    "strengths": ["APIs"],
    "improvements": ["Add tests"],
    "recommendations": [{"title": "Add tests", "description": "Use pytest."}],
    "project_recommendations": [],
    "resume_writing_improvements": [],
}


class FakeClient:
    def __init__(self, text=None, error=None):
        self._text, self._error = text, error
        self.messages = SimpleNamespace(create=self._create)

    def _create(self, **kwargs):
        if self._error:
            raise self._error
        return SimpleNamespace(content=[SimpleNamespace(text=self._text)])


def make(text=None, error=None):
    return AnthropicProvider(client=FakeClient(text, error), model="test-model")


def test_valid_response_is_parsed():
    result = make(json.dumps(VALID)).analyze("resume", "jd")
    assert result.requirements[0].name == "Python"
    assert result.category_ratings.projects == 80


def test_json_inside_markdown_fence_is_parsed():
    result = make("```json\n" + json.dumps(VALID) + "\n```").analyze("r", "j")
    assert result.skills == ["Python"]


def test_not_json_raises():
    with pytest.raises(AIProviderError):
        make("Sorry, I cannot do that").analyze("r", "j")


def test_invalid_status_raises():
    bad = json.loads(json.dumps(VALID))
    bad["requirements"][0]["status"] = "amazing"
    with pytest.raises(AIProviderError):
        make(json.dumps(bad)).analyze("r", "j")


def test_rating_out_of_range_raises():
    bad = json.loads(json.dumps(VALID))
    bad["category_ratings"]["projects"] = 150
    with pytest.raises(AIProviderError):
        make(json.dumps(bad)).analyze("r", "j")


def test_provider_failure_raises():
    with pytest.raises(AIProviderError):
        make(error=RuntimeError("network down")).analyze("r", "j")