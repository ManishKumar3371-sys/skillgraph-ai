from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import (
    AssessmentAttempt,
    CareerAnalytic,
    LearningRoadmap,
    User,
    UserSkill,
)
from app.schemas.schemas import PortfolioAnalyzeRequest
from app.services.analytics_service import get_recommended_projects
from app.services.gap_analysis_service import run_skill_gap_analysis
from app.services.skill_extraction_service import extract_skills_from_text

router = APIRouter(tags=["Analytics & Portfolio"])


@router.get("/analytics/dashboard")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    gap = run_skill_gap_analysis(user_id=current_user.id, db=db, job_title=current_user.target_role)
    user_skills = db.query(UserSkill).filter(UserSkill.user_id == current_user.id).all()
    verified_skills = [
        us for us in user_skills if us.verification_status in ("assessment_verified", "project_demonstrated")
    ]
    active_roadmap = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == current_user.id, LearningRoadmap.status == "active")
        .order_by(LearningRoadmap.created_at.desc())
        .first()
    )
    recent_assessments = (
        db.query(AssessmentAttempt)
        .filter(AssessmentAttempt.user_id == current_user.id)
        .order_by(AssessmentAttempt.created_at.desc())
        .limit(5)
        .all()
    )

    return {
        "target_role": current_user.target_role,
        "readiness_score": gap["readiness_score"],
        "total_skills": len(user_skills),
        "verified_skills": len(verified_skills),
        "missing_skills_count": gap["counts"]["missing"],
        "needs_improvement_count": gap["counts"]["needs_improvement"],
        "roadmap_progress": active_roadmap.progress_percent if active_roadmap else 0.0,
        "active_roadmap_title": active_roadmap.title if active_roadmap else None,
        "top_gaps": gap["skills"][:5],
        "categories": gap["categories"],
        "recent_assessments": [
            {
                "id": a.id,
                "skill_name": a.skill_name,
                "score_percent": a.score_percent,
                "passed": a.passed,
                "created_at": a.created_at,
            }
            for a in recent_assessments
        ],
    }


@router.get("/analytics/progress")
def get_progress_timeline(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    snaps = (
        db.query(CareerAnalytic)
        .filter(CareerAnalytic.user_id == current_user.id)
        .order_by(CareerAnalytic.recorded_at.asc())
        .limit(30)
        .all()
    )
    return [
        {
            "id": s.id,
            "readiness_score": s.readiness_score,
            "verified_skills_count": s.verified_skills_count,
            "total_skills_count": s.total_skills_count,
            "roadmap_completion": s.roadmap_completion,
            "recorded_at": s.recorded_at,
        }
        for s in snaps
    ]


@router.get("/projects/recommendations")
def project_recommendations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_recommended_projects(current_user, db)


@router.post("/portfolio/analyze")
def analyze_portfolio(
    payload: PortfolioAnalyzeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    notes = (payload.project_notes or "").strip()
    extracted = extract_skills_from_text(notes, db) if notes else {"skills": [], "count": 0}
    has_github = bool(payload.github_url and "github.com/" in payload.github_url.lower())
    has_portfolio = bool(payload.portfolio_url and payload.portfolio_url.startswith("http"))

    recommendations = []
    if not has_github:
        recommendations.append("Link a public GitHub profile with pinned repositories and clear READMEs.")
    if not has_portfolio:
        recommendations.append("Deploy at least 1 live demo (Vercel/Render) so reviewers can test your work.")
    if extracted["count"] < 3:
        recommendations.append("Document the exact technologies, architecture, and test coverage in your project notes.")
    if "testing" not in notes.lower() and "pytest" not in notes.lower():
        recommendations.append("Add automated unit/integration tests and a CI badge to prove production readiness.")

    return {
        "github_url": payload.github_url,
        "portfolio_url": payload.portfolio_url,
        "detected_skills": extracted["skills"],
        "indicators": {
            "has_github_link": has_github,
            "has_live_portfolio": has_portfolio,
            "documented_stack_count": extracted["count"],
            "mentions_testing": "test" in notes.lower() or "pytest" in notes.lower(),
        },
        "recommendations": recommendations or ["Strong portfolio signals! Keep adding architecture diagrams and test metrics."],
        "note": "Analyzed from submitted URLs and project descriptions; private repositories are never accessed.",
    }
