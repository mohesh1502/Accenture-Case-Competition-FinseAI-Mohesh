"""Pydantic models for LLM structured responses."""
from pydantic import BaseModel


class NarrativeResponse(BaseModel):
    headline: str
    explanation_paragraphs: list[str]
    key_drivers: list[str]
    confidence_note: str
    data_as_of: str
    generated_by: str
    evidence_ids: list[str] = []


class AbstentionResponse(BaseModel):
    abstained: bool = True
    confidence_score: float
    abstention_reason: str
    data_quality_issues: list[str] = []


class NLQIntentResponse(BaseModel):
    intent: str  # kpi_lookup, driver_query, trend, comparison, governance, general
    kpi_id: str | None = None
    dimension: str | None = None
    time_range: str | None = None


class ActionSuggestion(BaseModel):
    lever: str
    action_text: str
    owner_role: str
    rationale: str
