from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.models import (
    AssessmentAttempt,
    CareerAnalytic,
    LearningRoadmap,
    User,
    UserSkill,
)
from app.services.gap_analysis_service import run_skill_gap_analysis


def record_analytics_snapshot(user: User, db: Session) -> CareerAnalytic:
    gap = run_skill_gap_analysis(user_id=user.id, db=db, job_title=user.target_role)
    user_skills = db.query(UserSkill).filter(UserSkill.user_id == user.id).all()
    verified_count = sum(
        1 for us in user_skills if us.verification_status in ("assessment_verified", "project_demonstrated")
    )
    active_roadmap = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.user_id == user.id)
        .order_by(LearningRoadmap.created_at.desc())
        .first()
    )
    snap = CareerAnalytic(
        user_id=user.id,
        readiness_score=gap["readiness_score"],
        verified_skills_count=verified_count,
        total_skills_count=len(user_skills),
        roadmap_completion=active_roadmap.progress_percent if active_roadmap else 0.0,
    )
    db.add(snap)
    db.commit()
    db.refresh(snap)
    return snap


def get_recommended_projects(user: User, db: Session) -> List[Dict[str, Any]]:
    gap = run_skill_gap_analysis(user_id=user.id, db=db, job_title=user.target_role)
    missing_or_weak = {
        s["skill_name"]
        for s in gap["skills"]
        if s["classification"] in ("Missing", "Needs Improvement", "Not Verified")
    }

    catalog = [
        {
            "title": "RESTful Task & Issue Tracker API",
            "difficulty": "Intermediate",
            "required_skills": ["Python", "FastAPI", "REST APIs", "SQL & Relational DBs", "Software Testing"],
            "problem_statement": "Build a multi-user issue tracker with JWT auth, pagination, filtering, and automated Pytest suite.",
            "architecture": "FastAPI + SQLAlchemy + PostgreSQL/SQLite + Pytest + OpenAPI",
            "expected_outcome": "Demonstrates backend engineering, relational modeling, and API testing.",
        },
        {
            "title": "Interactive Algorithm & Graph Visualizer",
            "difficulty": "Intermediate",
            "required_skills": ["React", "TypeScript", "Data Structures", "Algorithms", "Git & GitHub"],
            "problem_statement": "Create a visual step-by-step playground for BFS, DFS, Dijkstra, and sorting algorithms.",
            "architecture": "React + TypeScript + Tailwind CSS + Vite + Vitest",
            "expected_outcome": "Proves strong CS fundamentals combined with clean frontend state management.",
        },
        {
            "title": "Containerized URL Shortener with Rate Limiting",
            "difficulty": "Advanced",
            "required_skills": ["Backend Development", "NoSQL & Caching", "System Design", "Docker & Containers", "Authentication & Security"],
            "problem_statement": "Design a high-throughput URL shortener with Redis caching, analytics counters, and Docker Compose.",
            "architecture": "FastAPI/Node.js + Redis + PostgreSQL + Docker Compose",
            "expected_outcome": "Covers system design, caching strategies, and containerization.",
        },
        {
            "title": "Semantic Resume & Job Matcher Microservice",
            "difficulty": "Advanced",
            "required_skills": ["Python", "Scikit-learn & ML", "NLP & Embeddings", "FastAPI", "Software Testing"],
            "problem_statement": "Build an NLP pipeline that extracts skills from PDFs and ranks job descriptions by cosine similarity.",
            "architecture": "Python + PyMuPDF + Scikit-learn TF-IDF + FastAPI",
            "expected_outcome": "Demonstrates applied ML/NLP engineering in a clean REST service.",
        },
    ]

    scored: List[Dict[str, Any]] = []
    for proj in catalog:
        overlap = [s for s in proj["required_skills"] if s in missing_or_weak]
        scored.append(
            {
                **proj,
                "closes_gaps": overlap,
                "relevance_score": len(overlap),
            }
        )
    scored.sort(key=lambda x: x["relevance_score"], reverse=True)
    return scored
