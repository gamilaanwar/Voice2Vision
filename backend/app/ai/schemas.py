"""
Pydantic schemas describing the STRUCTURED JSON the AI model must return
for each skill. These are used to validate/parse LLM output before any
of it is trusted or persisted to the database.
"""
from typing import Any, List, Optional, Literal

from pydantic import BaseModel, Field, field_validator

OwnerStatus = Literal["explicit", "suggested", "unclear", "missing"]
DeadlineStatus = Literal["explicit", "suggested", "unclear", "missing"]
Priority = Literal["Low", "Medium", "High"]
MissingInfoCategory = Literal[
    "missing_owner",
    "missing_deadline",
    "missing_requirements",
    "unclear_task",
    "ambiguous_responsibility",
    "unanswered_question",
]

# The model sometimes returns human-readable category labels instead of the
# exact enum values (e.g. "Deadline" instead of "missing_deadline"). Map the
# common variants back to the schema's literal values rather than failing.
_MISSING_INFO_CATEGORY_ALIASES = {
    "deadline": "missing_deadline",
    "missing deadline": "missing_deadline",
    "owner": "missing_owner",
    "missing owner": "missing_owner",
    "requirements": "missing_requirements",
    "scope": "missing_requirements",
    "content": "missing_requirements",
    "content/scope": "missing_requirements",
    "meeting details": "missing_requirements",
    "task": "unclear_task",
    "unclear": "unclear_task",
    "next steps": "unclear_task",
    "responsibility": "ambiguous_responsibility",
    "ambiguous responsibility": "ambiguous_responsibility",
    "question": "unanswered_question",
    "unanswered question": "unanswered_question",
}


def _coerce_evidence_list(v: Any) -> Any:
    """The model occasionally returns a bare quote string instead of a list of
    evidence objects for `evidence` fields. Wrap it instead of failing."""
    if isinstance(v, str):
        return [{"quote": v}]
    if isinstance(v, dict):
        return [v]
    return v


class EvidenceReference(BaseModel):
    segment_id: Optional[str] = Field(default=None, description="id of transcript segment, if known")
    speaker: Optional[str] = None
    quote: str = Field(description="short excerpt of the transcript that supports this output")
    start_time: Optional[float] = None
    end_time: Optional[float] = None


class ParticipantOut(BaseModel):
    name: str
    speaker_label: Optional[str] = None


class DecisionOut(BaseModel):
    decision: str
    stated_by: Optional[str] = None
    confidence: float = 0.5
    evidence: List[EvidenceReference] = []

    @field_validator("evidence", mode="before")
    @classmethod
    def _validate_evidence(cls, v: Any) -> Any:
        return _coerce_evidence_list(v)


class MissingInformationOut(BaseModel):
    category: MissingInfoCategory
    description: str
    related_task: Optional[str] = None

    @field_validator("category", mode="before")
    @classmethod
    def _normalize_category(cls, v: Any) -> Any:
        if isinstance(v, str):
            key = v.strip().lower()
            if key in _MISSING_INFO_CATEGORY_ALIASES:
                return _MISSING_INFO_CATEGORY_ALIASES[key]
            underscored = key.replace(" ", "_").replace("-", "_")
            if underscored in MissingInfoCategory.__args__:
                return underscored
        return v


class ConflictOut(BaseModel):
    description: str
    statement_1: str
    statement_1_speaker: Optional[str] = None
    statement_2: str
    statement_2_speaker: Optional[str] = None


class DependencyOut(BaseModel):
    task: str
    depends_on_task: str
    description: str
    evidence: List[EvidenceReference] = []

    @field_validator("evidence", mode="before")
    @classmethod
    def _validate_evidence(cls, v: Any) -> Any:
        return _coerce_evidence_list(v)


class ActionItemOut(BaseModel):
    task: str
    description: Optional[str] = None
    owner: Optional[str] = None
    owner_status: OwnerStatus = "missing"
    deadline: Optional[str] = None
    deadline_status: DeadlineStatus = "missing"
    priority: Priority = "Medium"
    confidence: float = 0.5
    missing_information: List[str] = []
    conflicts: List[str] = []
    evidence: List[EvidenceReference] = []

    @field_validator("priority", mode="before")
    @classmethod
    def _normalize_priority(cls, v: Any) -> Any:
        if isinstance(v, str):
            return v.strip().capitalize()
        return v

    @field_validator("evidence", mode="before")
    @classmethod
    def _validate_evidence(cls, v: Any) -> Any:
        return _coerce_evidence_list(v)


class MeetingAnalysis(BaseModel):
    """Output of the understand_meeting skill."""

    title: Optional[str] = None
    summary: str
    main_topics: List[str] = []
    participants: List[ParticipantOut] = []
    decisions: List[DecisionOut] = []
    action_items: List[ActionItemOut] = []
    dependencies: List[DependencyOut] = []
    conflicts: List[ConflictOut] = []
    missing_information: List[MissingInformationOut] = []


class ActionPlanItem(ActionItemOut):
    status: Literal["Pending Approval"] = "Pending Approval"


class ActionPlan(BaseModel):
    """Output of the create_action_plan skill."""

    items: List[ActionPlanItem] = []


class EmailDraftOut(BaseModel):
    """Output of the write_follow_up_email skill."""

    subject: str
    body: str
