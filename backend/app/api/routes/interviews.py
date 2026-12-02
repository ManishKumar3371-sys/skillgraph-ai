from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import InterviewSession, User
from app.schemas.schemas import InterviewEvaluateRequest, InterviewStartRequest
from app.services.interview_service import evaluate_interview_session, start_interview_session

router = APIRouter(prefix="/interviews", tags=["AI Mock Interviews"])


def _serialize_session(s: InterviewSession) -> dict:
    return {
        "id": s.id,
        "role_title": s.role_title,
        "interview_type": s.interview_type,
        "status": s.status,
        "questions": [{"id": q["id"], "question": q["question"]} for q in s.questions_data],
        "evaluation": s.evaluation_data,
        "overall_score": s.overall_score,
        "created_at": s.created_at,
    }


@router.post("/start")
def start_interview(
    payload: InterviewStartRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = start_interview_session(
        user_id=current_user.id,
        role_title=payload.role_title,
        interview_type=payload.interview_type,
        db=db,
    )
    return _serialize_session(session)


@router.post("/{interview_id}/evaluate")
def evaluate_interview(
    interview_id: int,
    payload: InterviewEvaluateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(InterviewSession)
        .filter(InterviewSession.id == interview_id, InterviewSession.user_id == current_user.id)
        .first()
    )
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found.")
    updated = evaluate_interview_session(session, payload.answers, db)
    return _serialize_session(updated)


@router.get("")
def list_interviews(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(InterviewSession)
        .filter(InterviewSession.user_id == current_user.id)
        .order_by(InterviewSession.created_at.desc())
        .all()
    )
    return [_serialize_session(s) for s in rows]
