from typing import List, Optional

from pydantic import BaseModel


class EvidenceOut(BaseModel):
    segment_id: Optional[str] = None
    speaker: Optional[str] = None
    text: Optional[str] = None
    start_time: Optional[float] = None
    end_time: Optional[float] = None


class DecisionOut(BaseModel):
    id: str
    decision: str
    stated_by: Optional[str]
    confidence: float
    evidence: List[EvidenceOut] = []

    class Config:
        from_attributes = True


class ActionItemOut(BaseModel):
    id: str
    task: str
    description: Optional[str]
    owner: Optional[str]
    owner_status: str
    deadline: Optional[str]
    deadline_status: str
    priority: str
    status: str
    confidence: float
    human_edited: str
    notes: Optional[str]
    missing_information: List[str] = []
    conflicts: List[str] = []
    evidence: List[EvidenceOut] = []

    class Config:
        from_attributes = True


class ActionItemUpdate(BaseModel):
    task: Optional[str] = None
    description: Optional[str] = None
    owner: Optional[str] = None
    deadline: Optional[str] = None
    priority: Optional[str] = None
    notes: Optional[str] = None


class DependencyOut(BaseModel):
    id: str
    action_item_id: str
    depends_on_action_item_id: Optional[str]
    description: str

    class Config:
        from_attributes = True


class ConflictOut(BaseModel):
    id: str
    description: str
    statement_1: Optional[str]
    statement_1_speaker: Optional[str]
    statement_2: Optional[str]
    statement_2_speaker: Optional[str]
    status: str

    class Config:
        from_attributes = True


class MissingInformationOut(BaseModel):
    id: str
    category: Optional[str]
    description: str
    status: str

    class Config:
        from_attributes = True


class AnalysisOut(BaseModel):
    decisions: List[DecisionOut] = []
    action_items: List[ActionItemOut] = []
    dependencies: List[DependencyOut] = []
    conflicts: List[ConflictOut] = []
    missing_information: List[MissingInformationOut] = []
