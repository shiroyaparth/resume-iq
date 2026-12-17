import json
import logging

from pydantic import ValidationError

from app.services.ai.provider import AIProviderError
from app.services.ai.schemas import AIAnalysis

logger = logging.getLogger(__name__)


def parse_ai_output(raw: str) -> AIAnalysis:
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