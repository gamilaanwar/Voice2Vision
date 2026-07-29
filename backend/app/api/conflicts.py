from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.action import Conflict
from app.schemas.action import ConflictOut

router = APIRouter()


def _get_conflict_or_404(db: Session, conflict_id: str) -> Conflict:
    conflict = db.query(Conflict).filter(Conflict.id == conflict_id).first()
    if not conflict:
        raise HTTPException(status_code=404, detail="Conflict not found")
    return conflict


@router.post("/{conflict_id}/resolve", response_model=ConflictOut)
def resolve_conflict(conflict_id: str, db: Session = Depends(get_db)):
    conflict = _get_conflict_or_404(db, conflict_id)
    conflict.status = "Resolved"
    db.commit()
    db.refresh(conflict)
    return conflict
