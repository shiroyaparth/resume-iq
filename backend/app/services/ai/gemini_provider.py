import logging
import os

import httpx
from dotenv import load_dotenv

from app.services.ai.parsing import parse_ai_output
from app.services.ai.prompts import SYSTEM_PROMPT, build_user_message
from app.services.ai.provider import AIProvider, AIProviderError
from app.services.ai.schemas import AIAnalysis

load_dotenv()
logger = logging.getLogger(__name__)

BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiProvider(AIProvider):
    def __init__(self, client=None, model: str | None = None):
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self._client = client

    def analyze(self, resume_text: str, job_description: str) -> AIAnalysis:
        api_key = os.getenv("GEMINI_API_KEY")
        if self._client is None and not api_key:
            logger.error("GEMINI_API_KEY is not set")
            raise AIProviderError("AI provider is not configured")

        client = self._client or httpx.Client(timeout=60.0)

        body = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": build_user_message(resume_text, job_description)}],
                }
            ],
            "generationConfig": {
                "temperature": 0,
                "maxOutputTokens": 4000,
                "responseMimeType": "application/json",
            },
        }

        try:
            response = client.post(
                f"{BASE_URL}/{self.model}:generateContent",
                headers={"x-goog-api-key": api_key or "test"},
                json=body,
            )
            if response.status_code != 200:
                logger.error("Gemini returned HTTP %s", response.status_code)
                raise AIProviderError("AI request failed")
            raw = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        except AIProviderError:
            raise
        except Exception as exc:
            logger.exception("AI request failed")
            raise AIProviderError("AI request failed") from exc

        return parse_ai_output(raw)