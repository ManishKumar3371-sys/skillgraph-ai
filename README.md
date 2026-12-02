# SkillGraph AI

**Build Your Skills. Understand Your Gaps. Navigate Your Career.**

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![NetworkX](https://img.shields.io/badge/NetworkX-DAG-indigo)](https://networkx.org/)

> **Live Demo (Vercel):** `https://skillgraph-ai.vercel.app` *(update after deploying)*  
> **Backend API & Swagger Docs (Render):** `https://skillgraph-ai-backend.onrender.com/docs` *(update after deploying)*

---

## Core Modules

1. **AI Resume Intelligence** — Upload PDF/DOCX/TXT resumes to extract canonical skills (exact + alias + TF-IDF cosine similarity), education, projects, completeness score, and improvement suggestions.
2. **Dynamic Skill Graph Engine** — Interactive `@xyflow/react` DAG powered by NetworkX, mapping prerequisite dependencies, topological learning order, and unlocked next skills.
3. **Intelligent Skill Gap & JD Analyzer** — Compare your profile against 5 built-in roles or any pasted job description using an explainable weighted readiness formula.
4. **30/60/90-Day Personalized Roadmap** — Prerequisite-ordered weekly milestones, daily tasks, curated resources, and progress tracking.
5. **Evidence-Based Skill Assessments** — Server-side graded technical quizzes that upgrade skills from `self_reported` to `assessment_verified`.
6. **AI Mock Interview Simulator** — Role-specific technical, HR, behavioral, and project interviews with structured rubric feedback.
7. **Project Recommendations & Portfolio Analyzer** — Gap-closing project suggestions plus GitHub/portfolio stack & testing evaluation.

## Explainable Readiness Formula

$$R = \frac{\sum_{i=1}^{n} w_i \cdot \min\left(1, \frac{\text{level}_i}{\text{target}_i}\right) \cdot \text{evidence\_multiplier}_i}{\sum_{i=1}^{n} w_i} \times 100$$

| Evidence Status | Multiplier |
|---|---|
| `assessment_verified` | `1.00` |
| `project_demonstrated` | `0.95` |
| `resume_extracted` | `0.78` |
| `self_reported` | `0.72` |

## Running Locally (Windows PowerShell)

### 1. Backend
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
Swagger docs: `http://127.0.0.1:8000/docs`

### 2. Frontend
```powershell
cd frontend
npm run dev
```
App URL: `http://localhost:5173`

### 3. Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
