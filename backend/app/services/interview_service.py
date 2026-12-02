from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.models import InterviewSession

INTERVIEW_TEMPLATES: Dict[str, List[Dict[str, Any]]] = {
    "technical": [
        {
            "id": "tech-1",
            "question": "How would you design a REST API endpoint with pagination, validation, and proper HTTP status codes?",
            "keywords": ["limit", "offset", "cursor", "status", "200", "201", "400", "422", "pydantic", "schema", "validation", "index"],
        },
        {
            "id": "tech-2",
            "question": "Explain how you diagnose and fix a slow SQL query in a production backend.",
            "keywords": ["index", "explain", "join", "scan", "cache", "redis", "n+1", "query", "optimize", "btree"],
        },
        {
            "id": "tech-3",
            "question": "How do you prevent security vulnerabilities such as SQL injection, broken auth, or untrusted input in web apps?",
            "keywords": ["orm", "parameterized", "jwt", "hash", "bcrypt", "sanitize", "cors", "authorization", "rate limit", "validation"],
        },
    ],
    "hr": [
        {
            "id": "hr-1",
            "question": "Tell me about a challenging technical problem you solved recently and what you learned from it.",
            "keywords": ["problem", "debug", "learned", "solution", "tested", "improved", "result", "team"],
        },
        {
            "id": "hr-2",
            "question": "Why are you targeting this role, and how are you bridging any remaining skill gaps?",
            "keywords": ["build", "learn", "practice", "roadmap", "project", "growth", "impact", "skills"],
        },
    ],
    "behavioral": [
        {
            "id": "beh-1",
            "question": "Describe a time you received critical feedback on your code or project. How did you respond?",
            "keywords": ["feedback", "review", "refactored", "understood", "improved", "collaborated", "outcome"],
        },
        {
            "id": "beh-2",
            "question": "How do you prioritize tasks when multiple deadlines compete for your attention?",
            "keywords": ["priority", "impact", "deadline", "break down", "communicate", "focus", "schedule"],
        },
    ],
    "project": [
        {
            "id": "proj-1",
            "question": "Walk me through the architecture of your best software project: why did you choose that stack and what trade-offs did you make?",
            "keywords": ["architecture", "database", "api", "frontend", "trade-off", "scale", "testing", "deploy"],
        },
        {
            "id": "proj-2",
            "question": "If traffic to your project grew 100x tomorrow, what would break first and how would you scale it?",
            "keywords": ["bottleneck", "database", "cache", "redis", "load balancer", "async", "queue", "stateless"],
        },
    ],
}


def start_interview_session(
    user_id: int, role_title: str, interview_type: str, db: Session
) -> InterviewSession:
    questions = INTERVIEW_TEMPLATES.get(interview_type, INTERVIEW_TEMPLATES["technical"])
    session = InterviewSession(
        user_id=user_id,
        role_title=role_title,
        interview_type=interview_type,
        status="in_progress",
        questions_data=questions,
        evaluation_data={},
        overall_score=0.0,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def evaluate_interview_session(
    session: InterviewSession, answers: List[Dict[str, str]], db: Session
) -> InterviewSession:
    answer_map = {a["question_id"]: a.get("answer", "") for a in answers}
    per_question: List[Dict[str, Any]] = []
    total_score = 0.0
    strengths: List[str] = []
    improvements: List[str] = []

    for q in session.questions_data:
        ans = answer_map.get(q["id"], "").strip()
        lower_ans = ans.lower()
        words = len(ans.split())
        kws = q.get("keywords", [])
        matched_kws = [k for k in kws if k in lower_ans]

        depth_score = min(40.0, (words / 45.0) * 40.0)
        concept_score = min(60.0, (len(matched_kws) / max(1, min(5, len(kws)))) * 60.0)
        q_score = round(depth_score + concept_score, 1)
        total_score += q_score

        if q_score >= 70:
            strengths.append(f"Strong technical coverage on '{q['id']}' (covered: {', '.join(matched_kws[:4])}).")
        else:
            missing = [k for k in kws if k not in matched_kws][:4]
            improvements.append(f"Expand '{q['id']}' with concrete concepts like: {', '.join(missing)}.")

        per_question.append(
            {
                "question_id": q["id"],
                "question": q["question"],
                "word_count": words,
                "matched_concepts": matched_kws,
                "score": q_score,
            }
        )

    overall = round(total_score / max(1, len(session.questions_data)), 1)
    session.status = "completed"
    session.overall_score = overall
    session.evaluation_data = {
        "overall_score": overall,
        "per_question": per_question,
        "strengths": strengths or ["Clear attempt at structuring your response."],
        "improvements": improvements or ["Keep adding concrete production trade-offs and metrics."],
        "disclaimer": "AI-rubric evaluation for practice only; distinct from verified skill assessments.",
    }
    db.commit()
    db.refresh(session)
    return session
