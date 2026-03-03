"""
Pydantic Models — v3.0 Nested Evaluations
==========================================
Supports rule-based pre-filter, similarity check, and
v3.0 nested AI audit results with evidence-based scoring.
"""

from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field


# ─── Input Models ────────────────────────────────────────────────

class QuestionItem(BaseModel):
    type: str
    question: str
    options: List[str] = Field(..., min_length=2)
    correctIndex: int = Field(..., ge=0)
    explanation: str = ""


class ReadingInput(BaseModel):
    id: str
    level: int = Field(..., ge=1, le=5)
    title: str
    content: str = Field(..., min_length=1)
    audioUrl: Optional[str] = None
    focusWords: List[str] = Field(default_factory=list)
    questions: List[QuestionItem] = Field(default_factory=list)
    selectedModel: str = Field(default="auto", description="auto, 1.5b, 7b")


# ─── Output Models ───────────────────────────────────────────────

class ScoreEvidence(BaseModel):
    """A single evaluation dimension with backend-calculated score + AI qualitative assessment."""
    score: float = Field(0.0, ge=0, le=10)
    error_level: str = "major"  # AI provides: none / minor / major
    reason: str = "N/A"
    quote: str = ""


class RiskFlags(BaseModel):
    """Risk indicators detected during audit."""
    irrelevant_paragraph_index: List[int] = Field(default_factory=list)
    repetition_detected: bool = False
    ambiguous_question_index: List[int] = Field(default_factory=list)


class CheckResult(BaseModel):
    """v3.0 nested audit result or rule-based failure."""
    is_pass: bool
    overall_score: float = Field(0.0, ge=0, le=10)

    # v3.0 AI evaluation dimensions (None when rule-based failure)
    paragraph_summaries: Optional[List[str]] = None
    coherence: Optional[ScoreEvidence] = None
    vocabulary: Optional[ScoreEvidence] = None
    grammar: Optional[ScoreEvidence] = None
    question_quality: Optional[ScoreEvidence] = None
    naturalness: Optional[ScoreEvidence] = None
    risk_flags: Optional[RiskFlags] = None
    confidence: Optional[float] = None

    # Rule-based failure fields
    rule_errors: Optional[List[str]] = None

    # General
    feedback_message: str = ""
    ai_corrected_version: Optional[Dict[str, Any]] = None


class CheckResponse(BaseModel):
    status: str = "success"
    result: CheckResult
