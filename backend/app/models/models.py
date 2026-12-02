from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    target_role = Column(String(120), default="Software Developer")
    experience_level = Column(String(60), default="Student / Fresher")
    weekly_hours = Column(Integer, default=12)
    bio = Column(Text, default="")
    github_url = Column(String(255), default="")
    portfolio_url = Column(String(255), default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    user_skills = relationship("UserSkill", back_populates="user", cascade="all, delete-orphan")
    roadmaps = relationship("LearningRoadmap", back_populates="user", cascade="all, delete-orphan")
    assessments = relationship("AssessmentAttempt", back_populates="user", cascade="all, delete-orphan")
    interviews = relationship("InterviewSession", back_populates="user", cascade="all, delete-orphan")
    analytics = relationship("CareerAnalytic", back_populates="user", cascade="all, delete-orphan")


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)
    raw_text = Column(Text, nullable=False)
    parsed_data = Column(JSON, nullable=False, default=dict)
    completeness_score = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="resumes")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, index=True, nullable=False)
    slug = Column(String(120), unique=True, index=True, nullable=False)
    category = Column(String(80), index=True, nullable=False)
    description = Column(Text, default="")
    difficulty_level = Column(String(40), default="intermediate")
    aliases = Column(JSON, default=list)


class SkillDependency(Base):
    __tablename__ = "skill_dependencies"

    id = Column(Integer, primary_key=True, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    prerequisite_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)

    __table_args__ = (UniqueConstraint("skill_id", "prerequisite_id", name="uq_skill_prereq"),)


class UserSkill(Base):
    __tablename__ = "user_skills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    level = Column(Integer, default=35)  # 0-100
    proficiency_label = Column(String(40), default="beginner")
    verification_status = Column(String(40), default="self_reported")
    confidence_score = Column(Float, default=0.5)
    last_practiced_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    __table_args__ = (UniqueConstraint("user_id", "skill_id", name="uq_user_skill"),)

    user = relationship("User", back_populates="user_skills")
    skill = relationship("Skill")


class JobRole(Base):
    __tablename__ = "job_roles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(120), unique=True, nullable=False)
    slug = Column(String(120), unique=True, index=True, nullable=False)
    category = Column(String(80), nullable=False)
    description = Column(Text, default="")
    avg_salary_range = Column(String(80), default="$70k - $120k")
    demand_level = Column(String(40), default="High")

    requirements = relationship("JobRequirement", back_populates="job_role", cascade="all, delete-orphan")


class JobRequirement(Base):
    __tablename__ = "job_requirements"

    id = Column(Integer, primary_key=True, index=True)
    job_role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    importance = Column(String(30), default="mandatory")  # mandatory, important, optional
    weight = Column(Float, default=1.0)
    min_level = Column(Integer, default=65)

    job_role = relationship("JobRole", back_populates="requirements")
    skill = relationship("Skill")


class SkillGapAnalysis(Base):
    __tablename__ = "skill_gap_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_role_id = Column(Integer, ForeignKey("job_roles.id", ondelete="SET NULL"), nullable=True)
    custom_job_title = Column(String(160), default="")
    readiness_score = Column(Float, nullable=False)
    formula_breakdown = Column(JSON, nullable=False, default=dict)
    results = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    target_role = Column(String(120), nullable=False)
    duration_days = Column(Integer, default=30)
    status = Column(String(30), default="active")  # active, paused, completed
    progress_percent = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="roadmaps")
    tasks = relationship("RoadmapTask", back_populates="roadmap", cascade="all, delete-orphan")


class RoadmapTask(Base):
    __tablename__ = "roadmap_tasks"

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    week_number = Column(Integer, nullable=False)
    day_number = Column(Integer, nullable=False)
    skill_name = Column(String(120), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, default="")
    task_type = Column(String(40), default="learn")  # learn, practice, project, assessment
    resource_url = Column(String(500), default="")
    estimated_minutes = Column(Integer, default=60)
    status = Column(String(30), default="pending")  # pending, completed, skipped
    skip_reason = Column(String(255), default="")
    completed_at = Column(DateTime(timezone=True), nullable=True)

    roadmap = relationship("LearningRoadmap", back_populates="tasks")


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String(120), nullable=False)
    difficulty = Column(String(30), default="intermediate")
    total_questions = Column(Integer, nullable=False)
    correct_answers = Column(Integer, nullable=False)
    score_percent = Column(Float, nullable=False)
    passed = Column(Boolean, default=False)
    answers_detail = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="assessments")


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role_title = Column(String(120), nullable=False)
    interview_type = Column(String(40), default="technical")
    status = Column(String(30), default="in_progress")
    questions_data = Column(JSON, default=list)
    evaluation_data = Column(JSON, default=dict)
    overall_score = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="interviews")


class CareerAnalytic(Base):
    __tablename__ = "career_analytics"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    readiness_score = Column(Float, default=0.0)
    verified_skills_count = Column(Integer, default=0)
    total_skills_count = Column(Integer, default=0)
    roadmap_completion = Column(Float, default=0.0)
    recorded_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="analytics")
