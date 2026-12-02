from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import JobRole, SkillGapAnalysis, User
from app.schemas.schemas import JobAnalyzeRequest, SkillGapRequest
from app.services.gap_analysis_service import (
    analyze_job_description_text,
    run_skill_gap_analysis,
)

router = APIRouter(tags=["Job Intelligence & Skill Gap"])


@router.get("/jobs/roles")
def list_job_roles(db: Session = Depends(get_db)):
    roles = db.query(JobRole).all()
    return [
        {
            "id": r.id,
            "title": r.title,
            "slug": r.slug,
            "category": r.category,
            "description": r.description,
            "avg_salary_range": r.avg_salary_range,
            "demand_level": r.demand_level,
            "requirements": [
                {
                    "skill_id": req.skill_id,
                    "skill_name": req.skill.name,
                    "category": req.skill.category,
                    "importance": req.importance,
                    "weight": req.weight,
                    "min_level": req.min_level,
                }
                for req in r.requirements
            ],
        }
        for r in roles
    ]


@router.post("/jobs/analyze")
def analyze_job(
    payload: JobAnalyzeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if payload.job_description and len(payload.job_description.strip()) >= 20:
        return analyze_job_description_text(payload.job_description, db)
    if payload.job_role_id:
        role = db.query(JobRole).filter(JobRole.id == payload.job_role_id).first()
        if not role:
            raise HTTPException(status_code=404, detail="Job role not found.")
        return {
            "source": "predefined_role",
            "title": role.title,
            "requirements": [
                {
                    "skill_id": req.skill_id,
                    "skill_name": req.skill.name,
                    "category": req.skill.category,
                    "importance": req.importance,
                    "weight": req.weight,
                    "min_level": req.min_level,
                }
                for req in role.requirements
            ],
        }
    raise HTTPException(status_code=400, detail="Provide a job_role_id or at least 20 characters of job_description.")


@router.post("/analysis/skill-gap")
def compute_skill_gap(
    payload: SkillGapRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return run_skill_gap_analysis(
        user_id=current_user.id,
        db=db,
        job_role_id=payload.job_role_id,
        job_title=payload.job_title or current_user.target_role,
        job_description=payload.job_description,
    )


@router.get("/analysis/history")
def list_analyses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(SkillGapAnalysis)
        .filter(SkillGapAnalysis.user_id == current_user.id)
        .order_by(SkillGapAnalysis.created_at.desc())
        .limit(15)
        .all()
    )
    return [
        {
            "id": r.id,
            "target_role": r.custom_job_title,
            "readiness_score": r.readiness_score,
            "results": r.results,
            "formula_breakdown": r.formula_breakdown,
            "created_at": r.created_at,
        }
        for r in rows
    ]
