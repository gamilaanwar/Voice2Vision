import json
from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.integrations.gmail.client import GmailNotConnectedError, GmailSendError, send_email
from app.models.action import ActionItem, EmailDraft
from app.models.meeting import Meeting
from app.schemas.email import EmailDraftOut, EmailDraftUpdate
from app.skills.write_follow_up_email import write_follow_up_email

router = APIRouter()


def _get_meeting_or_404(db: Session, meeting_id: str) -> Meeting:
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


def _get_draft_or_404(db: Session, draft_id: str) -> EmailDraft:
    draft = db.query(EmailDraft).filter(EmailDraft.id == draft_id).first()
    if not draft:
        raise HTTPException(status_code=404, detail="Email draft not found")
    return draft


def _write_draft_content(db: Session, meeting: Meeting):
    approved = db.query(ActionItem).filter(ActionItem.meeting_id == meeting.id, ActionItem.status == "Approved").all()
    if not approved:
        raise HTTPException(
            status_code=400,
            detail="No approved action items yet. Approve at least one action item before generating the follow-up email.",
        )

    approved_items_json = json.dumps(
        [
            {
                "task": a.task,
                "owner": a.owner,
                "owner_status": a.owner_status,
                "deadline": a.deadline,
                "deadline_status": a.deadline_status,
                "priority": a.priority,
            }
            for a in approved
        ],
        indent=2,
    )

    open_items = [m.description for m in meeting.missing_information] + [
        c.description for c in meeting.conflicts if c.status == "Unresolved"
    ]
    decisions = [d.decision for d in meeting.decisions]

    return write_follow_up_email(
        summary=meeting.summary or "",
        decisions=decisions,
        approved_items_json=approved_items_json,
        open_items=open_items,
    )


@router.post("/meetings/{meeting_id}/email/draft", response_model=EmailDraftOut)
def generate_email_draft(meeting_id: str, db: Session = Depends(get_db)):
    """Generates a brand new follow-up email draft for this meeting. A meeting
    can have any number of drafts, each independently addressed and sent."""
    meeting = _get_meeting_or_404(db, meeting_id)
    draft_out = _write_draft_content(db, meeting)

    new_draft = EmailDraft(meeting_id=meeting_id, subject=draft_out.subject, body=draft_out.body, status="Draft")
    db.add(new_draft)
    db.commit()
    db.refresh(new_draft)
    return new_draft


@router.get("/meetings/{meeting_id}/email", response_model=List[EmailDraftOut])
def list_email_drafts(meeting_id: str, db: Session = Depends(get_db)):
    _get_meeting_or_404(db, meeting_id)
    return (
        db.query(EmailDraft)
        .filter(EmailDraft.meeting_id == meeting_id)
        .order_by(EmailDraft.created_at.desc())
        .all()
    )


@router.patch("/emails/{draft_id}", response_model=EmailDraftOut)
def update_email_draft(draft_id: str, payload: EmailDraftUpdate, db: Session = Depends(get_db)):
    draft = _get_draft_or_404(db, draft_id)

    for field in ["to", "cc", "subject", "body"]:
        value = getattr(payload, field)
        if value is not None:
            setattr(draft, field, value)
            if draft.status == "Approved":
                # Editing an approved draft reverts it so it must be re-approved.
                draft.status = "Draft"

    db.commit()
    db.refresh(draft)
    return draft


@router.post("/emails/{draft_id}/regenerate", response_model=EmailDraftOut)
def regenerate_email_draft(draft_id: str, db: Session = Depends(get_db)):
    """Rewrites this draft's subject/body via AI, keeping its recipients."""
    draft = _get_draft_or_404(db, draft_id)
    meeting = _get_meeting_or_404(db, draft.meeting_id)
    draft_out = _write_draft_content(db, meeting)

    draft.subject = draft_out.subject
    draft.body = draft_out.body
    draft.status = "Draft"
    db.commit()
    db.refresh(draft)
    return draft


@router.post("/emails/{draft_id}/approve", response_model=EmailDraftOut)
def approve_email_draft(draft_id: str, db: Session = Depends(get_db)):
    draft = _get_draft_or_404(db, draft_id)
    if not draft.to:
        raise HTTPException(status_code=400, detail="Add at least one recipient (To) before approving.")
    draft.status = "Approved"
    db.commit()
    db.refresh(draft)
    return draft


@router.post("/emails/{draft_id}/send", response_model=EmailDraftOut)
def send_email_draft(draft_id: str, db: Session = Depends(get_db)):
    draft = _get_draft_or_404(db, draft_id)

    # SECURITY: enforced server-side, not just in the UI.
    if draft.status != "Approved":
        raise HTTPException(status_code=403, detail="Email must be approved before it can be sent.")

    try:
        result = send_email(to=draft.to, subject=draft.subject, body=draft.body, cc=draft.cc)
    except GmailNotConnectedError as e:
        raise HTTPException(status_code=409, detail=str(e)) from e
    except GmailSendError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e

    draft.status = "Sent"
    draft.sent_at = datetime.utcnow()
    draft.simulated = "true" if result.get("simulated") else "false"
    db.commit()
    db.refresh(draft)
    return draft


@router.delete("/emails/{draft_id}")
def delete_email_draft(draft_id: str, db: Session = Depends(get_db)):
    draft = _get_draft_or_404(db, draft_id)
    db.delete(draft)
    db.commit()
    return {"deleted": True}
