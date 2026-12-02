from datetime import datetime, timezone
from typing import Any, Dict, List
from sqlalchemy.orm import Session
from app.models.models import AssessmentAttempt, Skill, UserSkill

QUESTION_BANK: Dict[str, List[Dict[str, Any]]] = {
    "Python": [
        {
            "id": "py-1",
            "question": "What is the average time complexity of looking up a key in a Python dict?",
            "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"],
            "correct": 2,
            "explanation": "Python dictionaries are implemented as hash tables, giving O(1) average lookup.",
        },
        {
            "id": "py-2",
            "question": "Which keyword is used to create a generator function in Python?",
            "options": ["return", "yield", "async", "lambda"],
            "correct": 1,
            "explanation": "Using 'yield' turns a function into a lazy generator.",
        },
        {
            "id": "py-3",
            "question": "What does `with open('file.txt') as f:` guarantee?",
            "options": ["Faster disk I/O", "Automatic file closing even if an exception occurs", "Async reading", "JSON parsing"],
            "correct": 1,
            "explanation": "Context managers ensure __exit__ runs and closes the resource safely.",
        },
        {
            "id": "py-4",
            "question": "Which data structure in Python's standard library provides an O(1) popleft()?",
            "options": ["list", "tuple", "collections.deque", "set"],
            "correct": 2,
            "explanation": "deque is a double-ended queue optimized for O(1) appends and pops from both ends.",
        },
    ],
    "Data Structures": [
        {
            "id": "ds-1",
            "question": "Which data structure follows Last-In, First-Out (LIFO) ordering?",
            "options": ["Queue", "Stack", "Binary Heap", "Hash Table"],
            "correct": 1,
            "explanation": "A Stack pushes and pops from the top (LIFO).",
        },
        {
            "id": "ds-2",
            "question": "What is the height of a balanced binary search tree with N nodes?",
            "options": ["O(1)", "O(log N)", "O(N)", "O(N^2)"],
            "correct": 1,
            "explanation": "Balanced BSTs (AVL, Red-Black) maintain O(log N) height.",
        },
        {
            "id": "ds-3",
            "question": "Which traversal of a Binary Search Tree yields elements in sorted ascending order?",
            "options": ["Pre-order", "In-order", "Post-order", "Level-order"],
            "correct": 1,
            "explanation": "In-order traversal visits Left -> Root -> Right, producing sorted output for a BST.",
        },
    ],
    "Algorithms": [
        {
            "id": "alg-1",
            "question": "Which algorithm finds the shortest path in an unweighted graph?",
            "options": ["Depth-First Search (DFS)", "Breadth-First Search (BFS)", "Kruskal's", "QuickSort"],
            "correct": 1,
            "explanation": "BFS explores nodes layer by layer, guaranteeing shortest path in unweighted graphs.",
        },
        {
            "id": "alg-2",
            "question": "What is the worst-case time complexity of Merge Sort?",
            "options": ["O(n)", "O(n log n)", "O(n^2)", "O(log n)"],
            "correct": 1,
            "explanation": "Merge Sort always divides in half and merges in linear time: O(n log n).",
        },
        {
            "id": "alg-3",
            "question": "Dynamic Programming is most applicable when a problem has:",
            "options": ["No base case", "Overlapping subproblems and optimal substructure", "Only greedy choices", "Constant space"],
            "correct": 1,
            "explanation": "Memoization/tabulation exploits overlapping subproblems and optimal substructure.",
        },
    ],
    "REST APIs": [
        {
            "id": "rest-1",
            "question": "Which HTTP status code indicates a resource was successfully created?",
            "options": ["200 OK", "201 Created", "204 No Content", "400 Bad Request"],
            "correct": 1,
            "explanation": "201 Created is the standard response for successful resource creation (e.g. POST).",
        },
        {
            "id": "rest-2",
            "question": "Which HTTP method is idempotent and typically used to replace an entire resource?",
            "options": ["POST", "PUT", "CONNECT", "TRACE"],
            "correct": 1,
            "explanation": "PUT is idempotent and replaces the target resource with the request payload.",
        },
        {
            "id": "rest-3",
            "question": "What status code should an API return when a user is authenticated but lacks permission?",
            "options": ["401 Unauthorized", "403 Forbidden", "404 Not Found", "422 Unprocessable Entity"],
            "correct": 1,
            "explanation": "401 is for missing/invalid authentication; 403 is for insufficient authorization.",
        },
    ],
    "Git & GitHub": [
        {
            "id": "git-1",
            "question": "Which command creates and switches to a new branch in modern Git?",
            "options": ["git branch -d feat", "git switch -c feat", "git merge feat", "git stash"],
            "correct": 1,
            "explanation": "git switch -c <branch> (or git checkout -b) creates and checks out a new branch.",
        },
        {
            "id": "git-2",
            "question": "What is the difference between `git fetch` and `git pull`?",
            "options": [
                "No difference",
                "fetch downloads remote changes without merging; pull fetches and merges/rebases",
                "pull only updates tags",
                "fetch deletes local branches",
            ],
            "correct": 1,
            "explanation": "git fetch updates remote-tracking branches safely without altering your working branch.",
        },
        {
            "id": "git-3",
            "question": "Which file specifies untracked files that Git should ignore?",
            "options": [".gitconfig", ".gitignore", ".gitkeep", "README.md"],
            "correct": 1,
            "explanation": ".gitignore lists patterns of files and directories Git should not track.",
        },
    ],
    "SQL & Relational DBs": [
        {
            "id": "sql-1",
            "question": "Which SQL clause filters grouped rows after aggregation?",
            "options": ["WHERE", "HAVING", "ORDER BY", "DISTINCT"],
            "correct": 1,
            "explanation": "WHERE filters rows before GROUP BY; HAVING filters groups after aggregation.",
        },
        {
            "id": "sql-2",
            "question": "Why are B-Tree indexes added to frequently queried columns?",
            "options": ["To encrypt data", "To speed up SELECT lookups at the cost of extra write overhead", "To remove foreign keys", "To compress tables"],
            "correct": 1,
            "explanation": "Indexes allow O(log N) lookups instead of full table scans.",
        },
        {
            "id": "sql-3",
            "question": "Which JOIN returns all rows from the left table and matching rows from the right table?",
            "options": ["INNER JOIN", "LEFT JOIN", "CROSS JOIN", "SELF JOIN"],
            "correct": 1,
            "explanation": "LEFT JOIN preserves all left-table rows, filling NULLs when no right match exists.",
        },
    ],
    "React": [
        {
            "id": "react-1",
            "question": "Why should list items in React have a stable, unique `key` prop?",
            "options": ["For CSS styling", "So React's reconciliation can track item identity across renders", "To enable TypeScript", "To cache network requests"],
            "correct": 1,
            "explanation": "Keys help React identify which items changed, were added, or removed.",
        },
        {
            "id": "react-2",
            "question": "When does `useEffect(() => { ... }, [])` run?",
            "options": ["On every render", "Once after the initial mount", "Before the component renders", "Only on unmount"],
            "correct": 1,
            "explanation": "An empty dependency array runs the effect once after mount (and cleanup on unmount).",
        },
        {
            "id": "react-3",
            "question": "What happens if you mutate a state array directly instead of creating a new array in `setState`?",
            "options": ["Faster rendering", "React may skip re-rendering because the object reference didn't change", "Automatic persistence", "TypeScript error at runtime"],
            "correct": 1,
            "explanation": "React uses Object.is reference equality to detect state updates.",
        },
    ],
    "Software Testing": [
        {
            "id": "test-1",
            "question": "In the testing pyramid, which tests should be most numerous and fastest?",
            "options": ["End-to-end UI tests", "Unit tests", "Manual QA tests", "Load tests"],
            "correct": 1,
            "explanation": "Unit tests isolate small functions/modules, run in milliseconds, and form the base of the pyramid.",
        },
        {
            "id": "test-2",
            "question": "What is a Pytest fixture primarily used for?",
            "options": ["Deploying to production", "Providing reusable setup/teardown dependencies for tests", "Linting code", "Generating SQL migrations"],
            "correct": 1,
            "explanation": "Fixtures supply clean, isolated test state (e.g., test DB sessions, mock clients).",
        },
        {
            "id": "test-3",
            "question": "What does an integration test verify?",
            "options": ["CSS colors only", "That multiple modules (e.g., API + DB) work together correctly", "Only single-line math", "Compiler speed"],
            "correct": 1,
            "explanation": "Integration tests verify interactions across component boundaries.",
        },
    ],
}


def get_assessment_questions(skill_name: str) -> Dict[str, Any]:
    questions = QUESTION_BANK.get(skill_name)
    if not questions:
        # Generic engineering questions parameterized for any canonical skill
        questions = [
            {
                "id": f"gen-{skill_name[:4].lower()}-1",
                "question": f"When adopting {skill_name} in a production codebase, what is the strongest indicator of proficiency?",
                "options": [
                    "Copying snippets without tests",
                    "Applying core principles, handling edge cases, and writing automated tests",
                    "Avoiding documentation",
                    "Using global mutable state everywhere",
                ],
                "correct": 1,
                "explanation": f"Production proficiency in {skill_name} requires reliability, edge-case handling, and testability.",
            },
            {
                "id": f"gen-{skill_name[:4].lower()}-2",
                "question": f"What is the best way to verify your {skill_name} skills for a technical interview?",
                "options": [
                    "Listing it on a resume without projects",
                    "Building a documented project + passing objective assessments",
                    "Watching tutorials passively",
                    "Memorizing buzzwords",
                ],
                "correct": 1,
                "explanation": "Evidence-based verification combines practical projects and objective evaluations.",
            },
            {
                "id": f"gen-{skill_name[:4].lower()}-3",
                "question": f"Which practice most improves maintainability when working with {skill_name}?",
                "options": [
                    "Modular design, clear interfaces, and version control",
                    "Putting all logic in a single 2000-line file",
                    "Hardcoding secrets in source code",
                    "Skipping error handling",
                ],
                "correct": 0,
                "explanation": "Modularity, clean interfaces, and version control are foundational engineering practices.",
            },
        ]

    # Strip correct answers before sending to client
    public_questions = [
        {"id": q["id"], "question": q["question"], "options": q["options"]}
        for q in questions
    ]
    return {"skill_name": skill_name, "questions": public_questions, "pass_threshold": 66.0}


def grade_assessment(
    user_id: int,
    skill_name: str,
    difficulty: str,
    answers: Dict[str, int],
    db: Session,
) -> Dict[str, Any]:
    raw_questions = QUESTION_BANK.get(skill_name)
    if not raw_questions:
        raw_questions = [
            {
                "id": f"gen-{skill_name[:4].lower()}-1",
                "question": f"When adopting {skill_name} in a production codebase, what is the strongest indicator of proficiency?",
                "options": ["Copying snippets without tests", "Applying core principles, handling edge cases, and writing automated tests", "Avoiding documentation", "Using global mutable state everywhere"],
                "correct": 1,
                "explanation": f"Production proficiency in {skill_name} requires reliability, edge-case handling, and testability.",
            },
            {
                "id": f"gen-{skill_name[:4].lower()}-2",
                "question": f"What is the best way to verify your {skill_name} skills for a technical interview?",
                "options": ["Listing it on a resume without projects", "Building a documented project + passing objective assessments", "Watching tutorials passively", "Memorizing buzzwords"],
                "correct": 1,
                "explanation": "Evidence-based verification combines practical projects and objective evaluations.",
            },
            {
                "id": f"gen-{skill_name[:4].lower()}-3",
                "question": f"Which practice most improves maintainability when working with {skill_name}?",
                "options": ["Modular design, clear interfaces, and version control", "Putting all logic in a single 2000-line file", "Hardcoding secrets in source code", "Skipping error handling"],
                "correct": 0,
                "explanation": "Modularity, clean interfaces, and version control are foundational engineering practices.",
            },
        ]

    correct_count = 0
    details: List[Dict[str, Any]] = []
    for q in raw_questions:
        selected = answers.get(q["id"], -1)
        is_correct = selected == q["correct"]
        if is_correct:
            correct_count += 1
        details.append(
            {
                "question_id": q["id"],
                "question": q["question"],
                "selected_option": selected,
                "correct_option": q["correct"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
            }
        )

    total = len(raw_questions)
    score_percent = round((correct_count / max(1, total)) * 100, 1)
    passed = score_percent >= 66.0

    skill = db.query(Skill).filter(Skill.name == skill_name).first()
    if not skill:
        skill = db.query(Skill).first()

    attempt = AssessmentAttempt(
        user_id=user_id,
        skill_id=skill.id,
        skill_name=skill_name,
        difficulty=difficulty,
        total_questions=total,
        correct_answers=correct_count,
        score_percent=score_percent,
        passed=passed,
        answers_detail=details,
    )
    db.add(attempt)

    # Evidence-based verification: only upgrade to assessment_verified when passed
    if passed and skill:
        us = (
            db.query(UserSkill)
            .filter(UserSkill.user_id == user_id, UserSkill.skill_id == skill.id)
            .first()
        )
        new_level = max(70, int(score_percent))
        prof_label = "advanced" if new_level >= 85 else "intermediate"
        if us:
            us.level = max(us.level, new_level)
            us.proficiency_label = prof_label
            us.verification_status = "assessment_verified"
            us.confidence_score = 0.95
            us.last_practiced_at = datetime.now(timezone.utc)
        else:
            db.add(
                UserSkill(
                    user_id=user_id,
                    skill_id=skill.id,
                    level=new_level,
                    proficiency_label=prof_label,
                    verification_status="assessment_verified",
                    confidence_score=0.95,
                )
            )

    db.commit()
    db.refresh(attempt)

    return {
        "attempt_id": attempt.id,
        "skill_name": skill_name,
        "score_percent": score_percent,
        "correct_answers": correct_count,
        "total_questions": total,
        "passed": passed,
        "verification_updated": passed,
        "details": details,
    }
