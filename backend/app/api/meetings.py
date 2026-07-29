import json
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.agents.workflow import run_meeting_analysis_workflow
from app.database import get_db
from app.models.action import Conflict, Decision, Dependency, Evidence, MissingInformation, ActionItem
from app.models.meeting import Meeting, TranscriptSegment
from app.schemas.action import (
    AnalysisOut,
    ConflictOut,
    DecisionOut,
    DependencyOut,
    EvidenceOut,
    MissingInformationOut,
)
from app.schemas.meeting import (
    MeetingDetail,
    MeetingListItem,
    ParticipantOut,
    TranscriptPasteRequest,
    TranscriptSegmentOut,
)
from app.services.persistence import create_meeting_with_transcript
from app.services.transcript_parser import UnsupportedFileError, parse_transcript_file

router = APIRouter()


def _get_meeting_or_404(db: Session, meeting_id: str) -> Meeting:
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


def _run_pipeline(db: Session, transcript: str, title: Optional[str]) -> MeetingDetail:
    if not transcript or not transcript.strip():
        raise HTTPException(status_code=400, detail="Transcript is empty.")
    meeting = create_meeting_with_transcript(db, transcript=transcript, title=title)
    meeting = run_meeting_analysis_workflow(db, meeting)
    return MeetingDetail.model_validate(meeting)


@router.post("/transcript", response_model=MeetingDetail)
def submit_transcript(payload: TranscriptPasteRequest, db: Session = Depends(get_db)):
    """Accepts a pasted transcript as a JSON body."""
    meeting = _run_pipeline(db, payload.transcript, payload.title)
    return meeting


@router.post("/transcript/upload", response_model=MeetingDetail)
def submit_transcript_file(
    file: UploadFile = File(...),
    title: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
):
    """Accepts an uploaded transcript file (multipart)."""
    content = file.file.read()
    try:
        transcript_text = parse_transcript_file(file.filename, content)
    except UnsupportedFileError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    meeting = _run_pipeline(db, transcript_text, title or file.filename)
    return meeting


@router.get("", response_model=List[MeetingListItem])
def list_meetings(db: Session = Depends(get_db)):
    return db.query(Meeting).order_by(Meeting.created_at.desc()).all()


@router.get("/{meeting_id}", response_model=MeetingDetail)
def get_meeting(meeting_id: str, db: Session = Depends(get_db)):
    meeting = _get_meeting_or_404(db, meeting_id)
    return MeetingDetail.model_validate(meeting)


@router.delete("/{meeting_id}")
def delete_meeting(meeting_id: str, db: Session = Depends(get_db)):
    meeting = _get_meeting_or_404(db, meeting_id)
    db.delete(meeting)
    db.commit()
    return {"deleted": True}


@router.get("/{meeting_id}/transcript", response_model=List[TranscriptSegmentOut])
def get_transcript(meeting_id: str, db: Session = Depends(get_db)):
    _get_meeting_or_404(db, meeting_id)
    return (
        db.query(TranscriptSegment)
        .filter(TranscriptSegment.meeting_id == meeting_id)
        .order_by(TranscriptSegment.sequence_number)
        .all()
    )


@router.get("/{meeting_id}/transcript/{segment_id}", response_model=TranscriptSegmentOut)
def get_transcript_segment(meeting_id: str, segment_id: str, db: Session = Depends(get_db)):
    segment = (
        db.query(TranscriptSegment)
        .filter(TranscriptSegment.meeting_id == meeting_id, TranscriptSegment.id == segment_id)
        .first()
    )
    if not segment:
        raise HTTPException(status_code=404, detail="Transcript segment not found")
    return segment


def _evidence_for(db: Session, meeting_id: str, entity_type: str, entity_id: str) -> List[EvidenceOut]:
    rows = (
        db.query(Evidence)
        .filter(Evidence.meeting_id == meeting_id, Evidence.entity_type == entity_type, Evidence.entity_id == entity_id)
        .all()
    )
    out = []
    for row in rows:
        if not row.transcript_segment_id:
            continue
        seg = db.query(TranscriptSegment).filter(TranscriptSegment.id == row.transcript_segment_id).first()
        if seg:
            out.append(
                EvidenceOut(
                    segment_id=seg.id,
                    speaker=seg.speaker,
                    text=seg.text,
                    start_time=seg.start_time,
                    end_time=seg.end_time,
                )
            )
    return out


@router.get("/{meeting_id}/actions")
def get_actions(meeting_id: str, db: Session = Depends(get_db)):
    _get_meeting_or_404(db, meeting_id)
    from app.api.actions import _to_out

    items = db.query(ActionItem).filter(ActionItem.meeting_id == meeting_id).all()
    return [_to_out(a) for a in items]


@router.get("/{meeting_id}/analysis", response_model=AnalysisOut)
def get_analysis(meeting_id: str, db: Session = Depends(get_db)):
    _get_meeting_or_404(db, meeting_id)

    decisions = db.query(Decision).filter(Decision.meeting_id == meeting_id).all()
    decision_out = []
    for d in decisions:
        decision_out.append(
            DecisionOut(
                id=d.id,
                decision=d.decision,
                stated_by=d.stated_by,
                confidence=d.confidence,
                evidence=_evidence_for(db, meeting_id, "decision", d.id),
            )
        )

    action_items = db.query(ActionItem).filter(ActionItem.meeting_id == meeting_id).all()
    from app.schemas.action import ActionItemOut

    action_out = []
    for a in action_items:
        action_out.append(
            ActionItemOut(
                id=a.id,
                task=a.task,
                description=a.description,
                owner=a.owner,
                owner_status=a.owner_status,
                deadline=a.deadline,
                deadline_status=a.deadline_status,
                priority=a.priority,
                status=a.status,
                confidence=a.confidence,
                human_edited=a.human_edited,
                notes=a.notes,
                missing_information=json.loads(a.missing_information or "[]"),
                conflicts=json.loads(a.conflicts or "[]"),
                evidence=_evidence_for(db, meeting_id, "action_item", a.id),
            )
        )

    dependencies = db.query(Dependency).filter(Dependency.meeting_id == meeting_id).all()
    conflicts = db.query(Conflict).filter(Conflict.meeting_id == meeting_id).all()
    missing = db.query(MissingInformation).filter(MissingInformation.meeting_id == meeting_id).all()

    return AnalysisOut(
        decisions=decision_out,
        action_items=action_out,
        dependencies=[DependencyOut.model_validate(d) for d in dependencies],
        conflicts=[ConflictOut.model_validate(c) for c in conflicts],
        missing_information=[MissingInformationOut.model_validate(m) for m in missing],
    )
