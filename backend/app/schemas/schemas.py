from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=6, max_length=128)
    target_role: str = "Software Developer"
    experience_level: str = "Student / Fresher"
    weekly_hours: int = Field(default=12, ge=1, le=80)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    target_role: Optional[str] = None
    experience_level: Optional[str] = None
    weekly_hours: Optional[int] = Field(default=None, ge=1, le=80)
    bio: Optional[str] = None
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    target_role: str
    experience_level: str
    weekly_hours: int
    bio: str
    github_url: str
    portfolio_url: str
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class UserSkillUpsert(BaseModel):
    skill_name: str = Field(min_length=1, max_length=120)
    level: int = Field(default=40, ge=0, le=100)
    proficiency_label: Optional[str] = None
    verification_status: str = "self_reported"


class UserSkillOut(BaseModel):
    id: int
    skill_id: int
    skill_name: str
    category: str
    level: int
    proficiency_label: str
    verification_status: str
    confidence_score: float
    last_practiced_at: datetime


class ResumeTextRequest(BaseModel):
    filename: str = "pasted_resume.txt"
    text: str = Field(min_length=20)
    auto_apply_skills: bool = True


class ResumeAnalysisOut(BaseModel):
    id: int
    filename: str
    file_type: str
    completeness_score: float
    parsed_data: Dict[str, Any]
    created_at: datetime


class JobAnalyzeRequest(BaseModel):
    job_role_id: Optional[int] = None
    job_title: Optional[str] = None
    job_description: Optional[str] = None


class SkillGapRequest(BaseModel):
    job_role_id: Optional[int] = None
    job_title: Optional[str] = None
    job_description: Optional[str] = None


class RoadmapGenerateRequest(BaseModel):
    target_role: Optional[str] = None
    duration_days: Literal[30, 60, 90] = 30
    weekly_hours: Optional[int] = Field(default=None, ge=1, le=80)


class RoadmapTaskUpdate(BaseModel):
    status: str = Field(pattern="^(pending|completed|skipped)$")
    skip_reason: Optional[str] = ""


class AssessmentSubmitRequest(BaseModel):
    skill_name: str
    difficulty: str = "intermediate"
    answers: Dict[str, int]  # question_id -> selected option index


class InterviewStartRequest(BaseModel):
    role_title: str = "Software Developer"
    interview_type: str = Field(default="technical", pattern="^(technical|hr|behavioral|project)$")


class InterviewEvaluateRequest(BaseModel):
    answers: List[Dict[str, str]]  # [{"question_id": "...", "answer": "..."}]


class PortfolioAnalyzeRequest(BaseModel):
    github_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    project_notes: Optional[str] = None
