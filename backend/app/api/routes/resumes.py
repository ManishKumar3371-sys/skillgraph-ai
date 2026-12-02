from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models.models import Resume, User, UserSkill
from app.schemas.schemas import ResumeTextRequest
from app.services.analytics_service import record_analytics_snapshot
from app.services.resume_service import analyze_resume_text, extract_text_from_file

router = APIRouter(prefix="/resumes", tags=["Resume Intelligence"])
settings = get_settings()


def _apply_extracted_skills(user_id: int, parsed_data: dict, db: Session) -> int:
    added = 0
    for item in parsed_data.get("technical_skills", []):
        sid = item["skill_id"]
        existing = (
            db.query(UserSkill)
            .filter(UserSkill.user_id == user_id, UserSkill.skill_id == sid)
            .first()
        )
        if not existing:
            db.add(
                UserSkill(
                    user_id=user_id,
                    skill_id=sid,
                    level=45,
                    proficiency_label="beginner",
                    verification_status="resume_extracted",
                    confidence_score=item["confidence"],
                )
            )
            added += 1
    db.commit()
    return added


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    auto_apply_skills: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    content = await file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.max_upload_size_mb}MB limit.")
    try:
        raw_text, file_type = extract_text_from_file(file.filename or "resume.txt", content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        raise HTTPException(status_code=400, detail="Could not parse the uploaded document.")

    if len(raw_text.strip()) < 20:
        raise HTTPException(status_code=400, detail="Uploaded file contains insufficient readable text.")

    parsed = analyze_resume_text(raw_text, db)
    resume = Resume(
        user_id=current_user.id,
        filename=file.filename or "resume",
        file_type=file_type,
        raw_text=raw_text[:25000],
        parsed_data=parsed,
        completeness_score=parsed["completeness_score"],
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    applied_count = _apply_extracted_skills(current_user.id, parsed, db) if auto_apply_skills else 0
    if applied_count > 0:
        record_analytics_snapshot(current_user, db)

    return {
        "id": resume.id,
        "filename": resume.filename,
        "file_type": resume.file_type,
        "completeness_score": resume.completeness_score,
        "parsed_data": resume.parsed_data,
        "skills_added_to_profile": applied_count,
        "created_at": resume.created_at,
    }


@router.post("/analyze-text")
def analyze_pasted_resume(
    payload: ResumeTextRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    parsed = analyze_resume_text(payload.text, db)
    resume = Resume(
        user_id=current_user.id,
        filename=payload.filename,
        file_type="text",
        raw_text=payload.text[:25000],
        parsed_data=parsed,
        completeness_score=parsed["completeness_score"],
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    applied_count = _apply_extracted_skills(current_user.id, parsed, db) if payload.auto_apply_skills else 0
    if applied_count > 0:
        record_analytics_snapshot(current_user, db)

    return {
        "id": resume.id,
        "filename": resume.filename,
        "file_type": resume.file_type,
        "completeness_score": resume.completeness_score,
        "parsed_data": resume.parsed_data,
        "skills_added_to_profile": applied_count,
        "created_at": resume.created_at,
    }


@router.get("")
def list_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    items = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    return [
        {
            "id": r.id,
            "filename": r.filename,
            "file_type": r.file_type,
            "completeness_score": r.completeness_score,
            "parsed_data": r.parsed_data,
            "created_at": r.created_at,
        }
        for r in items
    ]
