import json
import logging
import os

from anthropic import Anthropic
from dotenv import load_dotenv
from pydantic import ValidationError

from app.services.ai.prompts import SYSTEM_PROMPT, build_user_message
from app.services.ai.provider import AIProvider, AIProviderError
from app.services.ai.schemas import AIAnalysis

load_dotenv()
logger = logging.getLogger(__name__)


class AnthropicProvider(AIProvider):
    def __init__(self, client=None, model: str | None = None):
        self.model = model or os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5")
        self._client = client

    def _get_client(self):
        if self._client is None:
            if not os.getenv("ANTHROPIC_API_KEY"):
                logger.error("ANTHROPIC_API_KEY is not set")
                raise AIProviderError("AI provider is not configured")
            self._client = Anthropic(timeout=60.0)
        return self._client

    def analyze(self, resume_text: str, job_description: str) -> AIAnalysis:
        client = self._get_client()

        try:
            message = client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0,
                system=SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": build_user_message(resume_text, job_description),
                    }
                ],
            )
            raw = message.content[0].text
        except Exception as exc:
            logger.exception("AI request failed")
            raise AIProviderError("AI request failed") from exc

        return self._parse(raw)

    @staticmethod
    def _parse(raw: str) -> AIAnalysis:
        start, end = raw.find("{"), raw.rfind("}")
        if start == -1 or end == -1:
            logger.error("AI response contained no JSON")
            raise AIProviderError("AI returned invalid output")

        try:
            data = json.loads(raw[start : end + 1])
            return AIAnalysis.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as exc:
            logger.error("AI response failed validation: %s", exc)
            raise AIProviderError("AI returned invalid output") from exc