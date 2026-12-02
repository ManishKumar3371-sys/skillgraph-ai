from datetime import datetime, timezone
from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.models import LearningRoadmap, RoadmapTask
from app.services.gap_analysis_service import run_skill_gap_analysis
from app.services.graph_service import build_skill_nx_graph
import networkx as nx

SKILL_RESOURCES = {
    "Python": "https://docs.python.org/3/tutorial/",
    "Data Structures": "https://visualgo.net/en",
    "Algorithms": "https://neetcode.io/roadmap",
    "REST APIs": "https://restfulapi.net/",
    "FastAPI": "https://fastapi.tiangolo.com/tutorial/",
    "Git & GitHub": "https://learngitbranching.js.org/",
    "SQL & Relational DBs": "https://sqlbolt.com/",
    "React": "https://react.dev/learn",
    "TypeScript": "https://www.typescriptlang.org/docs/",
    "Software Testing": "https://docs.pytest.org/en/stable/",
    "System Design": "https://github.com/donnemartin/system-design-primer",
    "Docker & Containers": "https://docs.docker.com/get-started/",
    "Authentication & Security": "https://owasp.org/www-project-top-ten/",
    "Backend Development": "https://roadmap.sh/backend",
    "JavaScript": "https://javascript.info/",
    "HTML/CSS": "https://web.dev/learn/",
}


def generate_personalized_roadmap(
    user_id: int,
    target_role: str,
    duration_days: int,
    weekly_hours: int,
    db: Session,
) -> LearningRoadmap:
    """Generate a structured 30/60/90-day roadmap ordered by DAG prerequisites & gap priority."""
    gap = run_skill_gap_analysis(user_id=user_id, db=db, job_title=target_role)
    g = build_skill_nx_graph(db)
    topo_index = {g.nodes[nid]["name"]: idx for idx, nid in enumerate(nx.topological_sort(g))}

    # Focus on Missing, Needs Improvement, and Not Verified skills
    focus_skills = [
        s for s in gap["skills"]
        if s["classification"] in ("Missing", "Needs Improvement", "Not Verified")
    ]
    if not focus_skills:
        focus_skills = gap["skills"][:5]

    # Sort by topological prerequisite order first, then priority score
    focus_skills.sort(key=lambda s: (topo_index.get(s["skill_name"], 999), -s["priority_score"]))

    total_weeks = max(4, duration_days // 7)
    minutes_per_task = max(30, min(90, int((weekly_hours * 60) / 5)))

    roadmap = LearningRoadmap(
        user_id=user_id,
        title=f"{duration_days}-Day {gap['target_role']} Mastery Plan",
        target_role=gap["target_role"],
        duration_days=duration_days,
        status="active",
        progress_percent=0.0,
    )
    db.add(roadmap)
    db.flush()

    tasks: List[RoadmapTask] = []
    day_counter = 1

    for week in range(1, total_weeks + 1):
        skill_item = focus_skills[(week - 1) % len(focus_skills)]
        sname = skill_item["skill_name"]
        res_url = SKILL_RESOURCES.get(sname, "https://roadmap.sh/")

        week_templates = [
            ("learn", f"{sname}: Core Concepts & Mental Model", f"Study {sname} fundamentals, syntax/architecture, and official docs to close your {skill_item['gap_points']}pt gap."),
            ("practice", f"{sname}: Hands-on Guided Exercises", f"Solve 4-5 targeted exercises on {sname} focusing on real-world edge cases."),
            ("project", f"{sname}: Mini-Build Integration", f"Build a small working module demonstrating {sname} for your {gap['target_role']} portfolio."),
            ("assessment", f"{sname}: Skill Verification Quiz", f"Complete the SkillGraph AI assessment for {sname} to earn verified status."),
        ]

        for offset, (ttype, title, desc) in enumerate(week_templates):
            if day_counter > duration_days:
                break
            tasks.append(
                RoadmapTask(
                    roadmap_id=roadmap.id,
                    week_number=week,
                    day_number=day_counter,
                    skill_name=sname,
                    title=title,
                    description=desc,
                    task_type=ttype,
                    resource_url=res_url,
                    estimated_minutes=minutes_per_task,
                    status="pending",
                )
            )
            day_counter += 2 if duration_days >= 60 else 1

    db.add_all(tasks)
    db.commit()
    db.refresh(roadmap)
    return roadmap


def recalculate_roadmap_progress(roadmap: LearningRoadmap, db: Session) -> LearningRoadmap:
    tasks = roadmap.tasks
    if not tasks:
        roadmap.progress_percent = 0.0
    else:
        done = sum(1 for t in tasks if t.status == "completed")
        roadmap.progress_percent = round((done / len(tasks)) * 100, 1)
        if roadmap.progress_percent >= 100.0:
            roadmap.status = "completed"
    roadmap.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(roadmap)
    return roadmap
