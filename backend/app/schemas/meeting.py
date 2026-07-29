import json
from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, field_validator


class TranscriptSegmentOut(BaseModel):
    id: str
    speaker: Optional[str]
    text: str
    start_time: Optional[float]
    end_time: Optional[float]
    sequence_number: int

    class Config:
        from_attributes = True


class ParticipantOut(BaseModel):
    id: str
    name: str
    email: Optional[str] = None
    speaker_label: Optional[str] = None

    class Config:
        from_attributes = True


class MeetingListItem(BaseModel):
    id: str
    title: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class MeetingDetail(BaseModel):
    id: str
    title: Optional[str]
    status: str
    error_message: Optional[str] = None
    summary: Optional[str] = None
    main_topics: List[str] = []
    participants: List[ParticipantOut] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

    @field_validator("main_topics", mode="before")
    @classmethod
    def _parse_main_topics(cls, v: Any) -> Any:
        # Stored on the ORM model as a JSON-encoded string (or None on error).
        if v is None:
            return []
        if isinstance(v, str):
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return []
        return v


class TranscriptPasteRequest(BaseModel):
    transcript: str
    title: Optional[str] = None
