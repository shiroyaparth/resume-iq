import json
from types import SimpleNamespace

import pytest

from app.services.ai.gemini_provider import GeminiProvider
from app.services.ai.provider import AIProviderError
from tests.test_ai_provider import VALID


class FakeHttp:
    def __init__(self, status=200, text=None, error=None):
        self.status, self.text, self.error = status, text, error

    def post(self, url, headers=None, json=None):
        if self.error:
            raise self.error
        payload = {"candidates": [{"content": {"parts": [{"text": self.text}]}}]}
        return SimpleNamespace(status_code=self.status, json=lambda: payload)


def make(**kwargs):
    return GeminiProvider(client=FakeHttp(**kwargs), model="test-model")


def test_valid_response_is_parsed():
    result = make(text=json.dumps(VALID)).analyze("r", "j")
    assert result.requirements[0].name == "Python"


def test_http_error_raises():
    with pytest.raises(AIProviderError):
        make(status=429, text="").analyze("r", "j")


def test_invalid_json_raises():
    with pytest.raises(AIProviderError):
        make(text="not json").analyze("r", "j")


def test_network_failure_raises():
    with pytest.raises(AIProviderError):
        make(error=RuntimeError("down")).analyze("r", "j")