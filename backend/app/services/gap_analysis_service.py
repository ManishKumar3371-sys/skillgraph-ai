import re
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models.models import JobRequirement, JobRole, Skill, SkillGapAnalysis, UserSkill
from app.services.skill_extraction_service import extract_skills_from_text

EVIDENCE_MULTIPLIER = {
    "assessment_verified": 1.0,
    "project_demonstrated": 0.95,
    "resume_extracted": 0.78,
    "self_reported": 0.72,
}


def analyze_job_description_text(job_description: str, db: Session) -> Dict[str, Any]:
    """Extract mandatory, important, and optional skills from raw JD text."""
    extracted = extract_skills_from_text(job_description, db)
    lower = job_description.lower()

    requirements: List[Dict[str, Any]] = []
    for item in extracted["skills"]:
        skill_lower = item["skill_name"].lower()
        # Check surrounding context for optional/preferred cues
        is_optional = bool(
            re.search(rf"(nice to have|preferred|bonus|plus|optional)[^.\n]{{0,80}}{re.escape(skill_lower)}", lower)
        )
        is_mandatory = bool(
            re.search(rf"(required|must have|mandatory|proficient in|strong)[^.\n]{{0,80}}{re.escape(skill_lower)}", lower)
        )
        if is_optional and not is_mandatory:
            importance, weight, min_level = "optional", 0.7, 50
        elif is_mandatory or item["confidence"] >= 0.92:
            importance, weight, min_level = "mandatory", 1.2, 70
        else:
            importance, weight, min_level = "important", 1.0, 60

        requirements.append(
            {
                "skill_id": item["skill_id"],
                "skill_name": item["skill_name"],
                "category": item["category"],
                "importance": importance,
                "weight": weight,
                "min_level": min_level,
                "confidence": item["confidence"],
            }
        )

    return {
        "source": "custom_job_description",
        "requirements": requirements,
        "total_extracted": len(requirements),
        "note": "Requirements extracted from user-provided text. Review before saving.",
    }


def run_skill_gap_analysis(
    user_id: int,
    db: Session,
    job_role_id: Optional[int] = None,
    job_title: Optional[str] = None,
    job_description: Optional[str] = None,
) -> Dict[str, Any]:
    """Compare user skills against a target role or custom JD and compute explainable readiness."""
    requirements: List[Dict[str, Any]] = []
    resolved_title = job_title or "Software Developer"
    role_obj: Optional[JobRole] = None

    if job_description and len(job_description.strip()) >= 20:
        jd_parsed = analyze_job_description_text(job_description, db)
        requirements = jd_parsed["requirements"]
        resolved_title = job_title or "Custom Job Description"
    else:
        if job_role_id:
            role_obj = db.query(JobRole).filter(JobRole.id == job_role_id).first()
        elif job_title:
            role_obj = db.query(JobRole).filter(JobRole.title.ilike(f"%{job_title}%")).first()
        if not role_obj:
            role_obj = db.query(JobRole).first()

        if role_obj:
            resolved_title = role_obj.title
            reqs = db.query(JobRequirement).filter(JobRequirement.job_role_id == role_obj.id).all()
            for r in reqs:
                requirements.append(
                    {
                        "skill_id": r.skill_id,
                        "skill_name": r.skill.name,
                        "category": r.skill.category,
                        "importance": r.importance,
                        "weight": r.weight,
                        "min_level": r.min_level,
                    }
                )

    user_skills = {
        us.skill_id: us
        for us in db.query(UserSkill).filter(UserSkill.user_id == user_id).all()
    }

    weighted_sum = 0.0
    total_weight = 0.0
    skill_breakdown: List[Dict[str, Any]] = []
    category_stats: Dict[str, Dict[str, Any]] = {}

    for req in requirements:
        sid = req["skill_id"]
        w = float(req["weight"])
        min_lvl = int(req["min_level"])
        us = user_skills.get(sid)

        current_level = us.level if us else 0
        verification = us.verification_status if us else "missing"
        multiplier = EVIDENCE_MULTIPLIER.get(verification, 0.72) if us else 0.0
        raw_ratio = min(1.0, current_level / max(1, min_lvl))
        effective_score = raw_ratio * multiplier

        weighted_sum += w * effective_score
        total_weight += w

        gap_points = max(0, min_lvl - current_level)
        if not us or current_level == 0:
            classification = "Missing"
            why = f"Required ({req['importance']}) for {resolved_title} at level {min_lvl}+."
        elif current_level >= min_lvl and verification in ("assessment_verified", "project_demonstrated"):
            classification = "Strong"
            why = f"Verified at {current_level}% (meets {min_lvl}% target)."
        elif current_level >= min_lvl:
            classification = "Not Verified"
            why = f"Self-reported/extracted at {current_level}%, but not yet verified via assessment."
        else:
            classification = "Needs Improvement"
            why = f"Current level {current_level}% is {gap_points} pts below target {min_lvl}%."

        priority_score = round(w * (1.0 - effective_score) * 100, 1)
        skill_breakdown.append(
            {
                "skill_id": sid,
                "skill_name": req["skill_name"],
                "category": req["category"],
                "importance": req["importance"],
                "weight": w,
                "current_level": current_level,
                "required_level": min_lvl,
                "gap_points": gap_points,
                "verification_status": verification,
                "classification": classification,
                "effective_contribution": round(effective_score * 100, 1),
                "priority_score": priority_score,
                "reason": why,
            }
        )

        cat = req["category"]
        if cat not in category_stats:
            category_stats[cat] = {"category": cat, "weighted_sum": 0.0, "total_weight": 0.0, "count": 0}
        category_stats[cat]["weighted_sum"] += w * effective_score
        category_stats[cat]["total_weight"] += w
        category_stats[cat]["count"] += 1

    readiness_score = round((weighted_sum / total_weight) * 100, 1) if total_weight > 0 else 0.0
    skill_breakdown.sort(key=lambda x: x["priority_score"], reverse=True)

    categories_summary = [
        {
            "category": c["category"],
            "readiness_percent": round((c["weighted_sum"] / c["total_weight"]) * 100, 1) if c["total_weight"] > 0 else 0.0,
            "skills_count": c["count"],
        }
        for c in category_stats.values()
    ]

    formula_breakdown = {
        "formula": "R = (sum(w_i * min(1, level_i / target_i) * evidence_multiplier_i) / sum(w_i)) * 100",
        "weighted_sum": round(weighted_sum, 3),
        "total_weight": round(total_weight, 3),
        "evidence_multipliers": EVIDENCE_MULTIPLIER,
        "disclaimer": "Estimated skill-readiness index based on current evidence; not a hiring probability.",
    }

    counts = {
        "strong": sum(1 for s in skill_breakdown if s["classification"] == "Strong"),
        "needs_improvement": sum(1 for s in skill_breakdown if s["classification"] == "Needs Improvement"),
        "missing": sum(1 for s in skill_breakdown if s["classification"] == "Missing"),
        "not_verified": sum(1 for s in skill_breakdown if s["classification"] == "Not Verified"),
    }

    analysis_record = SkillGapAnalysis(
        user_id=user_id,
        job_role_id=role_obj.id if role_obj else None,
        custom_job_title=resolved_title,
        readiness_score=readiness_score,
        formula_breakdown=formula_breakdown,
        results={
            "skills": skill_breakdown,
            "categories": categories_summary,
            "counts": counts,
        },
    )
    db.add(analysis_record)
    db.commit()
    db.refresh(analysis_record)

    return {
        "id": analysis_record.id,
        "target_role": resolved_title,
        "readiness_score": readiness_score,
        "counts": counts,
        "categories": categories_summary,
        "skills": skill_breakdown,
        "formula_breakdown": formula_breakdown,
        "created_at": analysis_record.created_at,
    }
