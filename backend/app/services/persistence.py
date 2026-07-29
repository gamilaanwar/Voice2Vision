"""
Persists AI-generated (validated) structured output into the database, wiring up
Evidence rows so every decision/action/dependency/conflict is traceable back to a
transcript segment.
"""
import json
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.ai.schemas import ActionPlan, MeetingAnalysis
from app.models.action import ActionItem, Conflict, Decision, Dependency, Evidence, MissingInformation
from app.models.meeting import Meeting, Participant, TranscriptSegment
from app.services.transcript_parser import split_into_segments


def create_meeting_with_transcript(db: Session, transcript: str, title: Optional[str] = None) -> Meeting:
    meeting = Meeting(title=title, transcript=transcript, status="processing")
    db.add(meeting)
    db.flush()

    for i, (speaker, text) in enumerate(split_into_segments(transcript)):
        db.add(
            TranscriptSegment(
                meeting_id=meeting.id,
                speaker=speaker,
                text=text,
                sequence_number=i,
            )
        )
    db.commit()
    db.refresh(meeting)
    return meeting


def _find_segment_id(db: Session, meeting_id: str, quote: Optional[str], speaker: Optional[str]) -> Optional[str]:
    if not quote:
        return None
    q = db.query(TranscriptSegment).filter(TranscriptSegment.meeting_id == meeting_id)
    if speaker:
        q = q.filter(TranscriptSegment.speaker.ilike(f"%{speaker}%"))
    candidates = q.all()
    quote_lower = quote.lower()[:60]
    for seg in candidates:
        if quote_lower and quote_lower[:20] in seg.text.lower():
            return seg.id
    # Fallback: search all segments regardless of speaker match
    for seg in db.query(TranscriptSegment).filter(TranscriptSegment.meeting_id == meeting_id).all():
        if quote_lower and quote_lower[:20] in seg.text.lower():
            return seg.id
    return None


def persist_meeting_analysis(db: Session, meeting: Meeting, analysis: MeetingAnalysis) -> None:
    meeting.title = meeting.title or analysis.title
    meeting.summary = analysis.summary
    meeting.main_topics = json.dumps(analysis.main_topics)

    for p in analysis.participants:
        db.add(Participant(meeting_id=meeting.id, name=p.name, speaker_label=p.speaker_label))

    for d in analysis.decisions:
        decision = Decision(
            meeting_id=meeting.id,
            decision=d.decision,
            stated_by=d.stated_by,
            confidence=d.confidence,
        )
        db.add(decision)
        db.flush()
        for ev in d.evidence:
            seg_id = _find_segment_id(db, meeting.id, ev.quote, ev.speaker)
            db.add(Evidence(meeting_id=meeting.id, entity_type="decision", entity_id=decision.id, transcript_segment_id=seg_id))

    for c in analysis.conflicts:
        conflict = Conflict(
            meeting_id=meeting.id,
            description=c.description,
            statement_1=c.statement_1,
            statement_1_speaker=c.statement_1_speaker,
            statement_2=c.statement_2,
            statement_2_speaker=c.statement_2_speaker,
            status="Unresolved",
        )
        db.add(conflict)

    for m in analysis.missing_information:
        db.add(
            MissingInformation(
                meeting_id=meeting.id,
                category=m.category,
                description=m.description,
                status="Open",
            )
        )

    db.commit()


def persist_action_plan(db: Session, meeting: Meeting, plan: ActionPlan) -> Dict[str, str]:
    """Persists action items from the AI-generated action plan. Returns a map of
    task text -> new ActionItem id, used to resolve dependencies afterwards."""
    task_to_id: Dict[str, str] = {}

    for item in plan.items:
        action = ActionItem(
            meeting_id=meeting.id,
            task=item.task,
            description=item.description,
            owner=item.owner,
            owner_status=item.owner_status,
            deadline=item.deadline,
            deadline_status=item.deadline_status,
            priority=item.priority,
            status="Pending Approval",
            confidence=item.confidence,
            missing_information=json.dumps(item.missing_information),
            conflicts=json.dumps(item.conflicts),
            human_edited="false",
        )
        db.add(action)
        db.flush()
        task_to_id[item.task] = action.id

        for ev in item.evidence:
            seg_id = _find_segment_id(db, meeting.id, ev.quote, ev.speaker)
            db.add(
                Evidence(
                    meeting_id=meeting.id,
                    entity_type="action_item",
                    entity_id=action.id,
                    transcript_segment_id=seg_id,
                )
            )

    db.commit()
    return task_to_id


def persist_dependencies(db: Session, meeting: Meeting, analysis: MeetingAnalysis, task_to_id: Dict[str, str]) -> None:
    for dep in analysis.dependencies:
        action_id = task_to_id.get(dep.task)
        depends_on_id = task_to_id.get(dep.depends_on_task)
        if not action_id:
            continue
        dependency = Dependency(
            meeting_id=meeting.id,
            action_item_id=action_id,
            depends_on_action_item_id=depends_on_id,
            description=dep.description,
        )
        db.add(dependency)
        db.flush()
        for ev in dep.evidence:
            seg_id = _find_segment_id(db, meeting.id, ev.quote, ev.speaker)
            db.add(
                Evidence(
                    meeting_id=meeting.id,
                    entity_type="dependency",
                    entity_id=dependency.id,
                    transcript_segment_id=seg_id,
                )
            )
    db.commit()
