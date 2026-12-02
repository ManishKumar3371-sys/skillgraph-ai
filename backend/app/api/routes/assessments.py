from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import AssessmentAttempt, User
from app.schemas.schemas import AssessmentSubmitRequest
from app.services.analytics_service import record_analytics_snapshot
from app.services.assessment_service import get_assessment_questions, grade_assessment

router = APIRouter(prefix="/assessments", tags=["Skill Assessments"])


@router.get("/questions")
def fetch_questions(
    skill_name: str = Query(..., min_length=1),
    current_user: User = Depends(get_current_user),
):
    return get_assessment_questions(skill_name)


@router.post("/submit")
def submit_assessment(
    payload: AssessmentSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = grade_assessment(
        user_id=current_user.id,
        skill_name=payload.skill_name,
        difficulty=payload.difficulty,
        answers=payload.answers,
        db=db,
    )
    if result["passed"]:
        record_analytics_snapshot(current_user, db)
    return result


@router.get("/history")
def assessment_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(AssessmentAttempt)
        .filter(AssessmentAttempt.user_id == current_user.id)
        .order_by(AssessmentAttempt.created_at.desc())
        .all()
    )
    return [
        {
            "id": a.id,
            "skill_name": a.skill_name,
            "difficulty": a.difficulty,
            "score_percent": a.score_percent,
            "correct_answers": a.correct_answers,
            "total_questions": a.total_questions,
            "passed": a.passed,
            "created_at": a.created_at,
        }
        for a in rows
    ]
