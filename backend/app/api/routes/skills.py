from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import Skill, User, UserSkill
from app.schemas.schemas import UserSkillUpsert
from app.services.analytics_service import record_analytics_snapshot
from app.services.graph_service import get_user_skill_graph
from app.services.skill_extraction_service import resolve_skill_by_name

router = APIRouter(prefix="/skills", tags=["Skills & Skill Graph"])


@router.get("/catalogue")
def list_canonical_skills(db: Session = Depends(get_db)):
    skills = db.query(Skill).order_by(Skill.category, Skill.name).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "slug": s.slug,
            "category": s.category,
            "difficulty_level": s.difficulty_level,
            "description": s.description,
        }
        for s in skills
    ]


@router.get("")
def list_user_skills(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = db.query(UserSkill).filter(UserSkill.user_id == current_user.id).all()
    return [
        {
            "id": us.id,
            "skill_id": us.skill_id,
            "skill_name": us.skill.name,
            "category": us.skill.category,
            "level": us.level,
            "proficiency_label": us.proficiency_label,
            "verification_status": us.verification_status,
            "confidence_score": us.confidence_score,
            "last_practiced_at": us.last_practiced_at,
        }
        for us in rows
    ]


@router.post("")
def upsert_user_skill(
    payload: UserSkillUpsert,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    skill, _ = resolve_skill_by_name(payload.skill_name, db)
    if not skill:
        raise HTTPException(
            status_code=404,
            detail=f"Skill '{payload.skill_name}' not found in canonical catalogue.",
        )

    prof = payload.proficiency_label
    if not prof:
        prof = "advanced" if payload.level >= 75 else "intermediate" if payload.level >= 45 else "beginner"

    existing = (
        db.query(UserSkill)
        .filter(UserSkill.user_id == current_user.id, UserSkill.skill_id == skill.id)
        .first()
    )
    if existing:
        existing.level = payload.level
        existing.proficiency_label = prof
        if existing.verification_status != "assessment_verified":
            existing.verification_status = payload.verification_status
        existing.last_practiced_at = datetime.now(timezone.utc)
        us = existing
    else:
        us = UserSkill(
            user_id=current_user.id,
            skill_id=skill.id,
            level=payload.level,
            proficiency_label=prof,
            verification_status=payload.verification_status,
            confidence_score=0.6 if payload.verification_status == "self_reported" else 0.85,
        )
        db.add(us)

    db.commit()
    db.refresh(us)
    record_analytics_snapshot(current_user, db)

    return {
        "id": us.id,
        "skill_id": us.skill_id,
        "skill_name": skill.name,
        "category": skill.category,
        "level": us.level,
        "proficiency_label": us.proficiency_label,
        "verification_status": us.verification_status,
        "confidence_score": us.confidence_score,
    }


@router.delete("/{user_skill_id}")
def delete_user_skill(
    user_skill_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    us = (
        db.query(UserSkill)
        .filter(UserSkill.id == user_skill_id, UserSkill.user_id == current_user.id)
        .first()
    )
    if not us:
        raise HTTPException(status_code=404, detail="User skill not found.")
    db.delete(us)
    db.commit()
    return {"deleted": True}


@router.get("/graph")
def get_skill_graph(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_skill_graph(current_user.id, db)
