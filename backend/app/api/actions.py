import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.action import ActionItem
from app.schemas.action import ActionItemOut, ActionItemUpdate

router = APIRouter()


def _get_action_or_404(db: Session, action_id: str) -> ActionItem:
    action = db.query(ActionItem).filter(ActionItem.id == action_id).first()
    if not action:
        raise HTTPException(status_code=404, detail="Action item not found")
    return action


def _to_out(a: ActionItem) -> ActionItemOut:
    return ActionItemOut(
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
        evidence=[],
    )


@router.get("/{action_id}", response_model=ActionItemOut)
def get_action(action_id: str, db: Session = Depends(get_db)):
    return _to_out(_get_action_or_404(db, action_id))


@router.patch("/{action_id}", response_model=ActionItemOut)
def update_action(action_id: str, payload: ActionItemUpdate, db: Session = Depends(get_db)):
    action = _get_action_or_404(db, action_id)

    changed = False
    for field in ["task", "description", "owner", "deadline", "priority", "notes"]:
        value = getattr(payload, field)
        if value is not None and value != getattr(action, field):
            setattr(action, field, value)
            changed = True

    if changed:
        action.human_edited = "true"
        # A human-supplied owner/deadline is now authoritative.
        if payload.owner is not None:
            action.owner_status = "explicit"
        if payload.deadline is not None:
            action.deadline_status = "explicit"

    db.commit()
    db.refresh(action)
    return _to_out(action)


@router.post("/{action_id}/approve", response_model=ActionItemOut)
def approve_action(action_id: str, db: Session = Depends(get_db)):
    action = _get_action_or_404(db, action_id)
    action.status = "Approved"
    db.commit()
    db.refresh(action)
    return _to_out(action)


@router.post("/{action_id}/reject", response_model=ActionItemOut)
def reject_action(action_id: str, db: Session = Depends(get_db)):
    action = _get_action_or_404(db, action_id)
    action.status = "Rejected"
    db.commit()
    db.refresh(action)
    return _to_out(action)
