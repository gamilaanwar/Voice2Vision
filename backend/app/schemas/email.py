from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class EmailDraftOut(BaseModel):
    id: str
    to: Optional[str]
    cc: Optional[str]
    subject: Optional[str]
    body: Optional[str]
    status: str
    sent_at: Optional[datetime]
    simulated: str

    class Config:
        from_attributes = True


class EmailDraftUpdate(BaseModel):
    to: Optional[str] = None
    cc: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
