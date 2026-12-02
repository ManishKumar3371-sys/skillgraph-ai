import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.services.seed_service import seed_database

TEST_DB_URL = "sqlite:///./test_skillgraph.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed_database(db)
    db.close()
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_end_to_end_user_journey(client):
    # 1. Register
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "student@skillgraph.ai",
            "full_name": "Aarav Sharma",
            "password": "securepassword123",
            "target_role": "Software Developer",
            "weekly_hours": 14,
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Resume intelligence
    resume_res = client.post(
        "/api/v1/resumes/analyze-text",
        headers=headers,
        json={
            "filename": "aarav_resume.txt",
            "text": (
                "Aarav Sharma\naarav@example.com\nhttps://github.com/aaravdev\n"
                "Education: B.Tech Computer Science\n"
                "Skills: Python, Java, MySQL, HTML, CSS, React, Git\n"
                "Projects: Built a student portal using React and Python."
            ),
            "auto_apply_skills": True,
        },
    )
    assert resume_res.status_code == 200
    rdata = resume_res.json()
    assert rdata["skills_added_to_profile"] >= 4
    assert rdata["completeness_score"] > 50

    # 3. Skill Graph
    graph_res = client.get("/api/v1/skills/graph", headers=headers)
    assert graph_res.status_code == 200
    gdata = graph_res.json()
    assert len(gdata["nodes"]) >= 20
    assert len(gdata["edges"]) >= 15

    # 4. Skill Gap Analysis
    gap_res = client.post(
        "/api/v1/analysis/skill-gap",
        headers=headers,
        json={"job_title": "Software Developer"},
    )
    assert gap_res.status_code == 200
    gap = gap_res.json()
    assert 0 <= gap["readiness_score"] <= 100
    assert "formula" in gap["formula_breakdown"]

    # 5. Roadmap Generation & Task Completion
    rm_res = client.post(
        "/api/v1/roadmaps/generate",
        headers=headers,
        json={"target_role": "Software Developer", "duration_days": 30},
    )
    assert rm_res.status_code == 200
    rm = rm_res.json()
    assert len(rm["tasks"]) >= 8
    first_task_id = rm["tasks"][0]["id"]

    patch_res = client.patch(
        f"/api/v1/roadmaps/{rm['id']}/tasks/{first_task_id}",
        headers=headers,
        json={"status": "completed"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["progress_percent"] > 0

    # 6. Skill Assessment & Evidence Verification
    q_res = client.get("/api/v1/assessments/questions?skill_name=Python", headers=headers)
    assert q_res.status_code == 200
    submit_res = client.post(
        "/api/v1/assessments/submit",
        headers=headers,
        json={
            "skill_name": "Python",
            "difficulty": "intermediate",
            "answers": {"py-1": 2, "py-2": 1, "py-3": 1, "py-4": 2},
        },
    )
    assert submit_res.status_code == 200
    assert submit_res.json()["passed"] is True
    assert submit_res.json()["verification_updated"] is True

    # 7. Mock Interview
    int_res = client.post(
        "/api/v1/interviews/start",
        headers=headers,
        json={"role_title": "Software Developer", "interview_type": "technical"},
    )
    assert int_res.status_code == 200
    sid = int_res.json()["id"]
    eval_res = client.post(
        f"/api/v1/interviews/{sid}/evaluate",
        headers=headers,
        json={
            "answers": [
                {
                    "question_id": "tech-1",
                    "answer": "Use limit and offset or cursor pagination, Pydantic schema validation, and return 200 or 201 or 422 status codes.",
                }
            ]
        },
    )
    assert eval_res.status_code == 200
    assert eval_res.json()["overall_score"] > 0

    # 8. Dashboard & Projects
    dash_res = client.get("/api/v1/analytics/dashboard", headers=headers)
    assert dash_res.status_code == 200
    assert dash_res.json()["verified_skills"] >= 1

    proj_res = client.get("/api/v1/projects/recommendations", headers=headers)
    assert proj_res.status_code == 200
    assert len(proj_res.json()) >= 3
