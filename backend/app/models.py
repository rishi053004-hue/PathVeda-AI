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
from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(160), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), default="student", nullable=False)
    avatar_color = Column(String(20), default="#6366f1")
    created_at = Column(DateTime, default=utcnow)

    profile = relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    student_skills = relationship("StudentSkill", back_populates="user", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="user", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="user", cascade="all, delete-orphan")


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    college = Column(String(200), default="Lakshmi Narain College of Technology, Bhopal")
    degree = Column(String(80), default="B.Tech")
    branch = Column(String(120), default="CSE - AI & ML")
    semester = Column(Integer, default=6)
    graduation_year = Column(Integer, default=2027)
    cgpa = Column(Float, default=8.2)
    bio = Column(Text, default="")
    interests = Column(JSON, default=list)
    preferred_domains = Column(JSON, default=list)
    career_goals = Column(Text, default="")
    aptitude_scores = Column(
        JSON,
        default=lambda: {
            "analytical": 70,
            "coding": 70,
            "systemDesign": 60,
            "communication": 75,
            "mathStats": 68,
        },
    )
    target_role_id = Column(Integer, ForeignKey("career_roles.id", ondelete="SET NULL"), nullable=True)
    saved_role_ids = Column(JSON, default=list)
    resume_summary = Column(JSON, default=dict)
    roadmap_progress = Column(JSON, default=list)  # [{"roleId": "1", "completedStepIds": [...]}]
    readiness_history = Column(JSON, default=list)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="profile")
    target_role = relationship("CareerRole", foreign_keys=[target_role_id])


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    skill_name = Column(String(100), unique=True, nullable=False, index=True)
    category = Column(String(60), default="Technical")


class StudentSkill(Base):
    __tablename__ = "student_skills"
    __table_args__ = (UniqueConstraint("user_id", "skill_id", name="uq_user_skill"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    proficiency_level = Column(Integer, default=3)
    source = Column(String(30), default="manual")

    user = relationship("User", back_populates="student_skills")
    skill = relationship("Skill")


class CareerRole(Base):
    __tablename__ = "career_roles"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(140), unique=True, nullable=False)
    slug = Column(String(140), unique=True, nullable=False, index=True)
    domain = Column(String(120), nullable=False)
    tagline = Column(String(255), default="")
    description = Column(Text, nullable=False)
    education_notes = Column(String(255), default="B.Tech / B.E. in CS, IT, AI/ML")
    salary_range_inr = Column(String(60), default="6 LPA - 18 LPA")
    salary_range_usd = Column(String(60), default="$75k - $145k")
    demand_level = Column(String(30), default="High")
    growth_rate = Column(String(30), default="+24% YoY")
    interests = Column(JSON, default=list)
    keywords = Column(JSON, default=list)
    top_companies = Column(JSON, default=list)
    roadmap_stages = Column(JSON, default=list)
    interview_questions = Column(JSON, default=list)

    career_skills = relationship("CareerSkill", back_populates="career_role", cascade="all, delete-orphan")


class CareerSkill(Base):
    __tablename__ = "career_skills"

    id = Column(Integer, primary_key=True, index=True)
    career_id = Column(Integer, ForeignKey("career_roles.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    target_level = Column(Integer, default=4)
    weight = Column(Integer, default=2)
    is_core = Column(Boolean, default=True)

    career_role = relationship("CareerRole", back_populates="career_skills")
    skill = relationship("Skill")


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    assessment_type = Column(String(40), default="comprehensive")
    domain_focus = Column(String(100), default="Multi-Domain")
    quiz_score = Column(Integer, nullable=True)
    total_questions = Column(Integer, nullable=True)
    answers_json = Column(JSON, default=dict)
    created_at = Column(DateTime, default=utcnow)

    user = relationship("User", back_populates="assessments")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    career_id = Column(Integer, ForeignKey("career_roles.id", ondelete="CASCADE"), nullable=False)
    match_score = Column(Float, nullable=False)
    readiness_score = Column(Float, nullable=False)
    breakdown = Column(JSON, default=dict)
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    explanation = Column(Text, nullable=False)
    feedback_rating = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=utcnow)

    user = relationship("User", back_populates="recommendations")
    career_role = relationship("CareerRole")


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id = Column(Integer, primary_key=True, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    skill_name = Column(String(100), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    provider = Column(String(120), nullable=False)
    url = Column(String(400), nullable=False)
    level = Column(String(30), default="Beginner")
    format = Column(String(30), default="Course")
    duration_hours = Column(Integer, default=10)
    is_free = Column(Boolean, default=True)
    rating = Column(Float, default=4.8)
