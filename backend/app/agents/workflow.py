"""
The Voice2Vision agent workflow orchestrator. Ties together the three skills in
sequence:

    transcript -> understand_meeting() -> MeetingAnalysis
               -> create_action_plan()  -> ActionPlan
               -> (persisted, awaiting human approval)

write_follow_up_email() is intentionally NOT part of this automatic pipeline —
it only runs after a human has approved action items (see api/email.py).
"""
import logging

from sqlalchemy.orm import Session

from app.ai.service import AIServiceError
from app.models.meeting import Meeting
from app.services.persistence import persist_action_plan, persist_dependencies, persist_meeting_analysis
from app.skills.create_action_plan import create_action_plan
from app.skills.understand_meeting import understand_meeting

logger = logging.getLogger("voice2vision.agent")


def run_meeting_analysis_workflow(db: Session, meeting: Meeting) -> Meeting:
    try:
        analysis = understand_meeting(meeting.transcript)
        persist_meeting_analysis(db, meeting, analysis)

        plan = create_action_plan(analysis)
        task_to_id = persist_action_plan(db, meeting, plan)
        persist_dependencies(db, meeting, analysis, task_to_id)

        meeting.status = "ready"
        meeting.error_message = None
        db.commit()
        db.refresh(meeting)
        return meeting
    except AIServiceError as e:
        logger.error("Meeting analysis workflow failed for meeting %s: %s", meeting.id, e)
        meeting.status = "error"
        meeting.error_message = str(e)
        db.commit()
        db.refresh(meeting)
        return meeting
    except Exception as e:  # noqa: BLE001
        logger.exception("Unexpected error in meeting analysis workflow")
        meeting.status = "error"
        meeting.error_message = f"Unexpected error: {e}"
        db.commit()
        db.refresh(meeting)
        return meeting
