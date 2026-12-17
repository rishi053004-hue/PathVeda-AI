from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RegisterInput(BaseModel):
    fullName: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=4, max_length=160)
    password: str = Field(..., min_length=6, max_length=128)
    college: Optional[str] = "Lakshmi Narain College of Technology, Bhopal"
    branch: Optional[str] = "CSE - AI & ML"
    semester: Optional[int] = 6
    graduationYear: Optional[int] = 2027


class LoginInput(BaseModel):
    email: str
    password: str


class SkillRatingInput(BaseModel):
    name: str
    proficiency: int = Field(default=3, ge=1, le=5)
    category: Optional[str] = None
    source: Optional[str] = "manual"


class ProfileUpdateInput(BaseModel):
    college: Optional[str] = None
    degree: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[int] = None
    graduationYear: Optional[int] = None
    cgpa: Optional[float] = Field(default=None, ge=0.0, le=10.0)
    bio: Optional[str] = None
    careerGoals: Optional[str] = None
    interests: Optional[List[str]] = None
    preferredDomains: Optional[List[str]] = None
    aptitudeScores: Optional[Dict[str, int]] = None
    skills: Optional[List[SkillRatingInput]] = None
    targetRole: Optional[str] = None


class SaveRoleInput(BaseModel):
    roleId: str
    setAsTarget: bool = False


class RoadmapToggleInput(BaseModel):
    roleId: str
    stepId: str


class AssessmentSubmitInput(BaseModel):
    domainFocus: Optional[str] = "Multi-Domain"
    skillRatings: List[SkillRatingInput] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)
    aptitudeScores: Dict[str, int] = Field(default_factory=dict)
    careerGoals: Optional[str] = None
    answers: Dict[str, Any] = Field(default_factory=dict)


class QuizSubmitInput(BaseModel):
    responses: Dict[str, int]


class CompareRolesInput(BaseModel):
    roleIds: List[str]


class FeedbackInput(BaseModel):
    rating: int = Field(..., ge=1, le=5)


class MentorChatInput(BaseModel):
    message: str = Field(..., min_length=1)


class AdminCareerInput(BaseModel):
    title: str
    domain: str
    description: str
    tagline: Optional[str] = ""
    salaryRangeINR: Optional[str] = "6 LPA - 18 LPA"
    demandLevel: Optional[str] = "High"
    requiredSkills: List[Dict[str, Any]] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)
    keywords: List[str] = Field(default_factory=list)


class AdminResourceInput(BaseModel):
    skillName: str
    title: str
    provider: str
    url: str
    level: Optional[str] = "Beginner"
    format: Optional[str] = "Course"
    durationHours: Optional[int] = 10
    isFree: Optional[bool] = True
