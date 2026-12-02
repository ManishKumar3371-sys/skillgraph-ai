import re
from sqlalchemy.orm import Session
from app.models.models import JobRequirement, JobRole, Skill, SkillDependency

CANONICAL_SKILLS = [
    # Programming Languages
    ("Python", "Programming", "beginner", ["py", "python3"], "General-purpose programming language for backend, scripting, and AI."),
    ("Java", "Programming", "intermediate", ["java se", "core java", "jdk"], "Object-oriented enterprise programming language."),
    ("JavaScript", "Programming", "beginner", ["js", "ecmascript", "es6"], "Core language of the web for interactive frontends and Node.js."),
    ("TypeScript", "Programming", "intermediate", ["ts"], "Typed superset of JavaScript for scalable applications."),
    # CS Fundamentals
    ("Data Structures", "CS Fundamentals", "intermediate", ["ds", "arrays", "trees", "graphs", "linked list"], "Core data organization structures: arrays, stacks, queues, trees, hash maps."),
    ("Algorithms", "CS Fundamentals", "intermediate", ["algo", "sorting", "dynamic programming", "dsa"], "Problem-solving algorithms, recursion, searching, sorting, and complexity."),
    ("System Design", "Architecture", "advanced", ["system design fundamentals", "distributed systems", "scalability"], "Designing scalable, fault-tolerant, and maintainable software architectures."),
    # Frontend
    ("HTML/CSS", "Frontend", "beginner", ["html", "css", "html5", "css3", "tailwind"], "Semantic markup and responsive styling for web interfaces."),
    ("React", "Frontend", "intermediate", ["reactjs", "react.js", "react beginner"], "Component-based UI library for building modern web apps."),
    ("State Management", "Frontend", "intermediate", ["redux", "zustand", "react query", "tanstack query"], "Managing client and server state in complex frontend apps."),
    # Backend
    ("REST APIs", "Backend", "intermediate", ["rest", "restful api", "api design", "http"], "Designing and consuming stateless HTTP APIs with proper status codes and schemas."),
    ("FastAPI", "Backend", "intermediate", ["fast api"], "High-performance Python web framework with automatic OpenAPI docs."),
    ("Node.js", "Backend", "intermediate", ["nodejs", "express", "expressjs"], "JavaScript runtime for building server-side applications."),
    ("Authentication & Security", "Backend", "intermediate", ["jwt", "oauth", "auth", "cybersecurity", "owasp"], "JWT, OAuth2, password hashing, RBAC, and secure coding practices."),
    ("Backend Development", "Backend", "intermediate", ["server-side", "backend", "microservices"], "End-to-end server architecture, middleware, validation, and business logic."),
    # Databases
    ("SQL & Relational DBs", "Databases", "beginner", ["sql", "mysql", "postgresql", "postgres", "sqlite"], "Relational data modeling, joins, indexing, and query optimization."),
    ("NoSQL & Caching", "Databases", "intermediate", ["mongodb", "redis", "dynamodb"], "Document stores, key-value caching, and non-relational data patterns."),
    # DevOps & Tools
    ("Git & GitHub", "DevOps & Tools", "beginner", ["git", "github", "version control"], "Version control, branching, pull requests, and collaborative workflows."),
    ("Docker & Containers", "DevOps & Tools", "intermediate", ["docker", "containerization", "docker compose"], "Containerizing applications for reproducible development and deployment."),
    ("CI/CD & Cloud", "DevOps & Tools", "advanced", ["ci/cd", "github actions", "aws", "vercel", "render"], "Automated testing, build pipelines, and cloud deployment."),
    # Testing
    ("Software Testing", "Testing", "intermediate", ["testing", "pytest", "unit testing", "vitest", "jest"], "Unit, integration, and end-to-end automated software testing."),
    # AI & Data
    ("NumPy & Pandas", "AI & Data", "beginner", ["numpy", "pandas", "data analysis"], "Data manipulation and numerical computing in Python."),
    ("Scikit-learn & ML", "AI & Data", "intermediate", ["scikit-learn", "sklearn", "machine learning", "ml"], "Classical machine learning models, evaluation, and feature engineering."),
    ("NLP & Embeddings", "AI & Data", "advanced", ["nlp", "spacy", "transformers", "sentence-transformers", "llm"], "Text processing, semantic similarity, and LLM integration."),
]

SKILL_PREREQUISITES = [
    ("Data Structures", "Python"),
    ("Algorithms", "Data Structures"),
    ("System Design", "Backend Development"),
    ("System Design", "SQL & Relational DBs"),
    ("JavaScript", "HTML/CSS"),
    ("TypeScript", "JavaScript"),
    ("React", "JavaScript"),
    ("React", "HTML/CSS"),
    ("State Management", "React"),
    ("FastAPI", "Python"),
    ("Node.js", "JavaScript"),
    ("REST APIs", "Git & GitHub"),
    ("Backend Development", "REST APIs"),
    ("Backend Development", "SQL & Relational DBs"),
    ("Authentication & Security", "REST APIs"),
    ("NoSQL & Caching", "SQL & Relational DBs"),
    ("Docker & Containers", "Git & GitHub"),
    ("CI/CD & Cloud", "Docker & Containers"),
    ("CI/CD & Cloud", "Software Testing"),
    ("Software Testing", "Git & GitHub"),
    ("NumPy & Pandas", "Python"),
    ("Scikit-learn & ML", "NumPy & Pandas"),
    ("NLP & Embeddings", "Scikit-learn & ML"),
]

JOB_ROLES = [
    {
        "title": "Software Developer",
        "category": "Core Engineering",
        "description": "Builds reliable full-lifecycle software applications with strong CS fundamentals, APIs, databases, and testing.",
        "avg_salary_range": "$75k - $125k",
        "demand_level": "Very High",
        "requirements": [
            ("Python", "mandatory", 1.2, 65),
            ("Data Structures", "mandatory", 1.3, 70),
            ("Algorithms", "mandatory", 1.3, 65),
            ("Git & GitHub", "mandatory", 1.1, 70),
            ("SQL & Relational DBs", "mandatory", 1.1, 65),
            ("REST APIs", "mandatory", 1.2, 65),
            ("Backend Development", "important", 1.0, 60),
            ("Software Testing", "important", 1.0, 60),
            ("System Design", "optional", 0.8, 50),
            ("React", "optional", 0.7, 50),
        ],
    },
    {
        "title": "Full-Stack Engineer",
        "category": "Web Engineering",
        "description": "Owns end-to-end web products across React/TypeScript frontends, REST APIs, relational databases, and cloud deployment.",
        "avg_salary_range": "$90k - $145k",
        "demand_level": "Very High",
        "requirements": [
            ("HTML/CSS", "mandatory", 1.0, 75),
            ("JavaScript", "mandatory", 1.2, 75),
            ("TypeScript", "important", 1.0, 65),
            ("React", "mandatory", 1.3, 75),
            ("REST APIs", "mandatory", 1.2, 70),
            ("Backend Development", "mandatory", 1.2, 70),
            ("SQL & Relational DBs", "mandatory", 1.1, 70),
            ("Authentication & Security", "important", 1.0, 60),
            ("Git & GitHub", "mandatory", 1.0, 75),
            ("Docker & Containers", "optional", 0.8, 55),
            ("Software Testing", "important", 0.9, 60),
        ],
    },
    {
        "title": "Backend Engineer",
        "category": "Systems & APIs",
        "description": "Architects scalable APIs, distributed services, database schemas, authentication, and automated CI/CD pipelines.",
        "avg_salary_range": "$95k - $155k",
        "demand_level": "High",
        "requirements": [
            ("Python", "mandatory", 1.2, 75),
            ("FastAPI", "important", 1.0, 65),
            ("REST APIs", "mandatory", 1.3, 75),
            ("Backend Development", "mandatory", 1.3, 75),
            ("SQL & Relational DBs", "mandatory", 1.2, 75),
            ("NoSQL & Caching", "important", 1.0, 60),
            ("Authentication & Security", "mandatory", 1.1, 70),
            ("System Design", "mandatory", 1.2, 65),
            ("Docker & Containers", "important", 1.0, 65),
            ("Software Testing", "mandatory", 1.1, 70),
            ("Git & GitHub", "mandatory", 1.0, 75),
        ],
    },
    {
        "title": "Frontend Engineer",
        "category": "Web Engineering",
        "description": "Crafts accessible, responsive, high-performance user interfaces with React, TypeScript, and modern state management.",
        "avg_salary_range": "$85k - $135k",
        "demand_level": "High",
        "requirements": [
            ("HTML/CSS", "mandatory", 1.3, 80),
            ("JavaScript", "mandatory", 1.3, 80),
            ("TypeScript", "mandatory", 1.2, 70),
            ("React", "mandatory", 1.4, 80),
            ("State Management", "important", 1.1, 65),
            ("REST APIs", "important", 1.0, 65),
            ("Git & GitHub", "mandatory", 1.0, 70),
            ("Software Testing", "important", 0.9, 60),
        ],
    },
    {
        "title": "AI / ML Engineer",
        "category": "Artificial Intelligence",
        "description": "Builds data pipelines, machine learning models, semantic search, and production AI-powered APIs.",
        "avg_salary_range": "$110k - $175k",
        "demand_level": "Very High",
        "requirements": [
            ("Python", "mandatory", 1.4, 80),
            ("Data Structures", "important", 1.0, 65),
            ("NumPy & Pandas", "mandatory", 1.2, 75),
            ("Scikit-learn & ML", "mandatory", 1.3, 75),
            ("NLP & Embeddings", "mandatory", 1.3, 70),
            ("FastAPI", "important", 1.0, 65),
            ("SQL & Relational DBs", "important", 1.0, 65),
            ("Git & GitHub", "mandatory", 1.0, 70),
            ("Docker & Containers", "optional", 0.8, 55),
        ],
    },
]


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def seed_database(db: Session) -> None:
    """Idempotently seed canonical skills, DAG prerequisites, and job roles."""
    existing_skills = {s.name: s for s in db.query(Skill).all()}
    for name, category, difficulty, aliases, desc in CANONICAL_SKILLS:
        if name not in existing_skills:
            skill = Skill(
                name=name,
                slug=slugify(name),
                category=category,
                difficulty_level=difficulty,
                aliases=aliases,
                description=desc,
            )
            db.add(skill)
            db.flush()
            existing_skills[name] = skill

    existing_deps = {
        (d.skill_id, d.prerequisite_id) for d in db.query(SkillDependency).all()
    }
    for skill_name, prereq_name in SKILL_PREREQUISITES:
        s = existing_skills.get(skill_name)
        p = existing_skills.get(prereq_name)
        if s and p and (s.id, p.id) not in existing_deps:
            db.add(SkillDependency(skill_id=s.id, prerequisite_id=p.id))
            existing_deps.add((s.id, p.id))

    existing_roles = {r.title: r for r in db.query(JobRole).all()}
    for role_cfg in JOB_ROLES:
        if role_cfg["title"] not in existing_roles:
            role = JobRole(
                title=role_cfg["title"],
                slug=slugify(role_cfg["title"]),
                category=role_cfg["category"],
                description=role_cfg["description"],
                avg_salary_range=role_cfg["avg_salary_range"],
                demand_level=role_cfg["demand_level"],
            )
            db.add(role)
            db.flush()
            for req_skill, importance, weight, min_level in role_cfg["requirements"]:
                s = existing_skills.get(req_skill)
                if s:
                    db.add(
                        JobRequirement(
                            job_role_id=role.id,
                            skill_id=s.id,
                            importance=importance,
                            weight=weight,
                            min_level=min_level,
                        )
                    )
    db.commit()
