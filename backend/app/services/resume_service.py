import io
import re
from typing import Any, Dict, List
import fitz  # PyMuPDF
from docx import Document
from sqlalchemy.orm import Session
from app.services.skill_extraction_service import extract_skills_from_text

SOFT_SKILLS = [
    "communication",
    "teamwork",
    "leadership",
    "problem solving",
    "time management",
    "agile",
    "scrum",
    "mentoring",
    "collaboration",
    "analytical thinking",
]


def extract_text_from_file(filename: str, content: bytes) -> tuple[str, str]:
    lower = filename.lower()
    if lower.endswith(".pdf"):
        doc = fitz.open(stream=content, filetype="pdf")
        text = "\n".join(page.get_text("text") for page in doc)
        return text.strip(), "pdf"
    if lower.endswith(".docx"):
        doc = Document(io.BytesIO(content))
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text.strip() for cell in row.cells if cell.text.strip()))
        return "\n".join(parts).strip(), "docx"
    if lower.endswith(".txt"):
        return content.decode("utf-8", errors="ignore").strip(), "txt"
    raise ValueError("Unsupported file format. Please upload PDF, DOCX, or TXT.")


def analyze_resume_text(text: str, db: Session) -> Dict[str, Any]:
    """Parse resume text deterministically into structured sections & skill inventory."""
    email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    phone_match = re.search(r"(\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", text)
    github_match = re.search(r"https?://(?:www\.)?github\.com/[A-Za-z0-9_.-]+", text, re.I)
    linkedin_match = re.search(r"https?://(?:www\.)?linkedin\.com/in/[A-Za-z0-9_.-]+", text, re.I)

    lines = [l.strip() for l in text.splitlines() if l.strip()]
    candidate_name = lines[0][:80] if lines else "Candidate"

    lower_text = text.lower()
    education_keywords = ["b.tech", "b.e.", "bachelor", "master", "m.tech", "university", "college", "cgpa", "gpa", "degree", "b.sc", "computer science"]
    experience_keywords = ["experience", "intern", "internship", "engineer", "developer", "worked", "company", "employment"]
    project_keywords = ["project", "built", "developed", "implemented", "architected", "deployed", "repository"]
    cert_keywords = ["certified", "certification", "certificate", "aws", "coursera", "udemy"]

    education_lines = [l for l in lines if any(k in l.lower() for k in education_keywords)][:5]
    experience_lines = [l for l in lines if any(k in l.lower() for k in experience_keywords)][:6]
    project_lines = [l for l in lines if any(k in l.lower() for k in project_keywords)][:6]
    cert_lines = [l for l in lines if any(k in l.lower() for k in cert_keywords)][:4]

    extracted_tech = extract_skills_from_text(text, db)
    found_soft = [s.title() for s in SOFT_SKILLS if s in lower_text]

    # Completeness scoring (deterministic, transparent)
    checks = {
        "has_contact_email": bool(email_match),
        "has_github_or_linkedin": bool(github_match or linkedin_match),
        "has_education": len(education_lines) > 0,
        "has_experience_or_internship": len(experience_lines) > 0,
        "has_projects": len(project_lines) > 0,
        "has_sufficient_technical_skills": extracted_tech["count"] >= 4,
        "has_soft_skills": len(found_soft) >= 1,
    }
    completeness_score = round(sum(1 for v in checks.values() if v) / len(checks) * 100, 1)

    suggestions: List[str] = []
    if not checks["has_github_or_linkedin"]:
        suggestions.append("Add your GitHub profile and LinkedIn URL so recruiters and portfolio analyzers can verify your work.")
    if not checks["has_projects"]:
        suggestions.append("Include 2-3 concrete projects with tech stack, architecture, and measurable outcomes.")
    if not checks["has_experience_or_internship"]:
        suggestions.append("Highlight internships, open-source contributions, or freelance engineering work.")
    if extracted_tech["count"] < 5:
        suggestions.append("List core engineering skills explicitly (e.g., Git, REST APIs, Testing, Databases) in a dedicated Skills section.")
    if not checks["has_soft_skills"]:
        suggestions.append("Include collaboration, problem-solving, or agile teamwork examples in your experience bullets.")

    return {
        "candidate_name": candidate_name,
        "contact": {
            "email": email_match.group(0) if email_match else None,
            "phone": phone_match.group(0) if phone_match else None,
            "github": github_match.group(0) if github_match else None,
            "linkedin": linkedin_match.group(0) if linkedin_match else None,
        },
        "education": education_lines,
        "experience": experience_lines,
        "projects": project_lines,
        "certifications": cert_lines,
        "technical_skills": extracted_tech["skills"],
        "soft_skills": found_soft,
        "completeness_checks": checks,
        "completeness_score": completeness_score,
        "suggestions": suggestions,
    }
