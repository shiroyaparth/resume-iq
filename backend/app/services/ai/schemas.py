from typing import Literal

from pydantic import BaseModel, Field

Importance = Literal["required", "preferred", "nice_to_have"]
Status = Literal["strong", "partial", "related", "missing"]
EvidenceLevel = Literal["experience", "project", "skills_list", "none"]


class Requirement(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    importance: Importance
    status: Status
    evidence_level: EvidenceLevel
    evidence: str = Field(default="", max_length=400)
    explanation: str = Field(default="", max_length=400)


class CategoryRatings(BaseModel):
    experience: int = Field(ge=0, le=100)
    projects: int = Field(ge=0, le=100)
    responsibilities: int = Field(ge=0, le=100)
    education: int = Field(ge=0, le=100)
    alignment: int = Field(ge=0, le=100)


class Summary(BaseModel):
    assessment: str = Field(max_length=800)
    suitability: str = Field(max_length=300)
    strongest_areas: list[str] = Field(max_length=6)
    biggest_gaps: list[str] = Field(max_length=6)


class TextItem(BaseModel):
    title: str = Field(max_length=120)
    description: str = Field(max_length=400)


class WritingIssue(BaseModel):
    issue: str = Field(max_length=300)
    suggestion: str = Field(max_length=400)


class AIAnalysis(BaseModel):
    """What the AI must return. The score is NOT here; the backend calculates it."""

    summary: Summary
    requirements: list[Requirement] = Field(min_length=1, max_length=40)
    category_ratings: CategoryRatings
    skills: list[str] = Field(max_length=40)
    strengths: list[str] = Field(max_length=8)
    improvements: list[str] = Field(max_length=8)
    recommendations: list[TextItem] = Field(max_length=6)
    project_recommendations: list[TextItem] = Field(max_length=5)
    resume_writing_improvements: list[WritingIssue] = Field(max_length=8)