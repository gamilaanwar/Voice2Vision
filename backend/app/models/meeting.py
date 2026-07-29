import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, Integer, Float, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


def gen_id():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_id)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(String, primary_key=True, default=gen_id)
    title = Column(String, nullable=True)
    transcript = Column(Text, nullable=False)
    status = Column(String, default="processing")  # processing, ready, error
    error_message = Column(Text, nullable=True)
    summary = Column(Text, nullable=True)
    main_topics = Column(Text, nullable=True)  # JSON-encoded list
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    participants = relationship("Participant", back_populates="meeting", cascade="all, delete-orphan")
    segments = relationship("TranscriptSegment", back_populates="meeting", cascade="all, delete-orphan")
    decisions = relationship("Decision", back_populates="meeting", cascade="all, delete-orphan")
    action_items = relationship("ActionItem", back_populates="meeting", cascade="all, delete-orphan")
    dependencies = relationship(
        "Dependency", cascade="all, delete-orphan", foreign_keys="Dependency.meeting_id"
    )
    evidence = relationship("Evidence", cascade="all, delete-orphan", foreign_keys="Evidence.meeting_id")
    conflicts = relationship("Conflict", back_populates="meeting", cascade="all, delete-orphan")
    missing_information = relationship("MissingInformation", back_populates="meeting", cascade="all, delete-orphan")
    email_drafts = relationship("EmailDraft", back_populates="meeting", cascade="all, delete-orphan")


class Participant(Base):
    __tablename__ = "participants"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)
    name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    speaker_label = Column(String, nullable=True)

    meeting = relationship("Meeting", back_populates="participants")


class TranscriptSegment(Base):
    __tablename__ = "transcript_segments"

    id = Column(String, primary_key=True, default=gen_id)
    meeting_id = Column(String, ForeignKey("meetings.id"), nullable=False)
    speaker = Column(String, nullable=True)
    text = Column(Text, nullable=False)
    start_time = Column(Float, nullable=True)
    end_time = Column(Float, nullable=True)
    sequence_number = Column(Integer, nullable=False)

    meeting = relationship("Meeting", back_populates="segments")
