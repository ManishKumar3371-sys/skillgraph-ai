# SkillGraph AI

**Build Your Skills. Understand Your Gaps. Navigate Your Career.**

SkillGraph AI is an evidence-based Career Intelligence, Skill Gap Analysis, and Personalized Learning Platform built with **FastAPI**, **SQLAlchemy**, **NetworkX**, **Scikit-learn**, **React**, **TypeScript**, **Tailwind CSS**, **React Flow**, and **Recharts**.

## Architecture

- **Backend (`backend/`)**: Modular FastAPI REST API (`/api/v1`) with SQLAlchemy ORM (SQLite default for instant local runs, PostgreSQL-ready via `DATABASE_URL`), JWT + bcrypt authentication, PyMuPDF/python-docx resume parsing, TF-IDF semantic skill matching, NetworkX DAG prerequisite engine, explainable readiness scoring, 30/60/90-day roadmap generator, server-side graded assessments, and mock interview rubric evaluation.
- **Frontend (`frontend/`)**: React + TypeScript + Vite SaaS dashboard with dark/light mode, interactive React Flow Skill Graph, Recharts analytics, and full API integration.

## Explainable Readiness Formula

$$R = \frac{\sum_{i=1}^{n} w_i \cdot \min\left(1, \frac{\text{level}_i}{\text{target}_i}\right) \cdot \text{evidence\_multiplier}_i}{\sum_{i=1}^{n} w_i} \times 100$$

Where `evidence_multiplier` distinguishes:
- `assessment_verified`: `1.00`
- `project_demonstrated`: `0.95`
- `resume_extracted`: `0.78`
- `self_reported`: `0.72`

## Running Locally (Windows PowerShell)

### 1. Start Backend
```powershell
cd backend
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```
API docs available at `http://127.0.0.1:8000/docs`.

### 2. Start Frontend
```powershell
cd frontend
npm run dev
```
Open `http://localhost:5173`.

### 3. Run Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
