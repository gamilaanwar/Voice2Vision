import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


def gen_id():
    return str(uuid.uuid4())


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)
    decision = Column(Text, nullable=False)
    stated_by = Column(String, nullable=True)
    confidence = Column(Float, default=0.5)
    approval_status = Column(String, default="Pending Approval")
    created_at = Column(DateTime, default=datetime.utcnow)

    meeting = relationship("Meeting", back_populates="decisions")
    evidence = relationship(
        "Evidence",
        primaryjoin="and_(Evidence.entity_type=='decision', foreign(Evidence.entity_id)==Decision.id)",
        viewonly=True,
    )


class ActionItem(Base):
    __tablename__ = "action_items"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)

    task = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    owner = Column(String, nullable=True)
    owner_status = Column(String, default="missing")  # explicit, suggested, unclear, missing

    deadline = Column(String, nullable=True)
    deadline_status = Column(String, default="missing")  # explicit, suggested, unclear, missing

    priority = Column(String, default="Medium")  # Low, Medium, High
    status = Column(String, default="Pending Approval")  # Pending Approval, Approved, Rejected
    confidence = Column(Float, default=0.5)

    missing_information = Column(Text, nullable=True)  # JSON list of strings
    conflicts = Column(Text, nullable=True)  # JSON list of strings

    human_edited = Column(String, default="false")  # "true"/"false" flag preserved across edits
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    meeting = relationship("Meeting", back_populates="action_items")


class Dependency(Base):
    __tablename__ = "dependencies"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)
    action_item_id = Column(String, ForeignKey("action_items.id", ondelete="CASCADE"), nullable=False)
    depends_on_action_item_id = Column(
        String, ForeignKey("action_items.id", ondelete="CASCADE"), nullable=True
    )
    description = Column(Text, nullable=False)


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)
    entity_type = Column(String, nullable=False)  # decision, action_item, dependency, conflict, missing_information
    entity_id = Column(String, nullable=False)
    transcript_segment_id = Column(
        String, ForeignKey("transcript_segments.id", ondelete="CASCADE"), nullable=True
    )


class Conflict(Base):
    __tablename__ = "conflicts"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)
    description = Column(Text, nullable=False)
    statement_1 = Column(Text, nullable=True)
    statement_1_speaker = Column(String, nullable=True)
    statement_2 = Column(Text, nullable=True)
    statement_2_speaker = Column(String, nullable=True)
    status = Column(String, default="Unresolved")

    meeting = relationship("Meeting", back_populates="conflicts")


class MissingInformation(Base):
    __tablename__ = "missing_information"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)
    category = Column(String, nullable=True)  # missing_owner, missing_deadline, etc.
    description = Column(Text, nullable=False)
    status = Column(String, default="Open")

    meeting = relationship("Meeting", back_populates="missing_information")


class EmailDraft(Base):
    __tablename__ = "email_drafts"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)
    to = Column(Text, nullable=True)
    cc = Column(Text, nullable=True)
    subject = Column(String, nullable=True)
    body = Column(Text, nullable=True)
    status = Column(String, default="Draft")  # Draft, Approved, Sent
    sent_at = Column(DateTime, nullable=True)
    simulated = Column(String, default="false")
    created_at = Column(DateTime, default=datetime.utcnow)

    meeting = relationship("Meeting", back_populates="email_drafts")
