from abc import ABC, abstractmethod

from app.services.ai.schemas import AIAnalysis


class AIProviderError(Exception):
    """Raised when the AI service fails or returns unusable output."""


class AIProvider(ABC):
    """Interface for any AI model provider. The analysis engine only uses this."""

    @abstractmethod
    def analyze(self, resume_text: str, job_description: str) -> AIAnalysis:
        """Return validated evidence. Raise AIProviderError on failure."""