from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import LearningRoadmap, RoadmapTask, User
from app.schemas.schemas import RoadmapGenerateRequest, RoadmapTaskUpdate
from app.services.roadmap_service import (
    generate_personalized_roadmap,
    recalculate_roadmap_progress,
)

router = APIRouter(prefix="/roadmaps", tags=["Learning Roadmaps"])


def _serialize_roadmap(rm: LearningRoadmap) -> dict:
    return {
        "id": rm.id,
        "title": rm.title,
        "target_role": rm.target_role,
        "duration_days": rm.duration_days,
        "status": rm.status,
        "progress_percent": rm.progress_percent,
        "created_at": rm.created_at,
        "tasks": [
            {
                "id": t.id,
                "week_number": t.week_number,
                "day_number": t.day_number,
                "skill_name": t.skill_name,
                "title": t.title,
                "description": t.description,
                "task_type": t.task_type,
                "resource_url": t.resource_url,
                "estimated_minutes": t.estimated_minutes,
                "status": t.status,
                "skip_reason": t.skip_reason,
                "completed_at": t.completed_at,
            }
            for t in sorted(rm.tasks, key=lambda x: (x.day_number, x.id))
        ],
    }


@router.post("/generate")
def generate_roadmap(
    payload: RoadmapGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rm = generate_personalized_roadmap(
        user_id=current_user.id,
        target_role=payload.target_role or current_user.target_role,
        duration_days=payload.duration_days,
        weekly_hours=payload.weekly_hours or current_user.weekly_hours,
        db=db,
    )
    return _serialize_roadmap(rm)


@router.get("")
def list_roadmaps(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id)
        .order_by(LearningRoadmap.created_at.desc())
        .all()
    )
    return [_serialize_roadmap(rm) for rm in rows]


@router.patch("/{roadmap_id}/tasks/{task_id}")
def update_task_status(
    roadmap_id: int,
    task_id: int,
    payload: RoadmapTaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == roadmap_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    task = (
        db.query(RoadmapTask)
        .filter(RoadmapTask.id == task_id, RoadmapTask.roadmap_id == rm.id)
        .first()
    )
    if not task:
        raise HTTPException(status_code=404, detail="Task not found.")

    task.status = payload.status
    task.skip_reason = payload.skip_reason or ""
    task.completed_at = datetime.now(timezone.utc) if payload.status == "completed" else None
    db.commit()

    rm = recalculate_roadmap_progress(rm, db)
    return _serialize_roadmap(rm)


@router.patch("/{roadmap_id}/status")
def toggle_roadmap_status(
    roadmap_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if status not in ("active", "paused"):
        raise HTTPException(status_code=400, detail="Status must be 'active' or 'paused'.")
    rm = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == roadmap_id, LearningRoadmap.user_id == current_user.id)
        .first()
    )
    if not rm:
        raise HTTPException(status_code=404, detail="Roadmap not found.")
    rm.status = status
    db.commit()
    db.refresh(rm)
    return _serialize_roadmap(rm)
