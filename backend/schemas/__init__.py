from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime


class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str
    role: str
    name: Optional[str] = None


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v


class UserResponse(BaseModel):
    id: int
    email: str
    role: str
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ProfileCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    college: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[int] = None
    cgpa: Optional[float] = None
    programming_languages: Optional[List[str]] = []
    frameworks: Optional[List[str]] = []
    databases: Optional[List[str]] = []
    cloud_skills: Optional[List[str]] = []
    soft_skills: Optional[List[str]] = []
    career_goal: Optional[str] = None
    interests: Optional[List[str]] = []
    github: Optional[str] = None
    linkedin: Optional[str] = None
    portfolio: Optional[str] = None
    bio: Optional[str] = None


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    name: str
    phone: Optional[str] = None
    college: Optional[str] = None
    branch: Optional[str] = None
    semester: Optional[int] = None
    cgpa: Optional[float] = None
    programming_languages: Optional[List[str]] = []
    frameworks: Optional[List[str]] = []
    databases: Optional[List[str]] = []
    cloud_skills: Optional[List[str]] = []
    soft_skills: Optional[List[str]] = []
    career_goal: Optional[str] = None
    interests: Optional[List[str]] = []
    github: Optional[str] = None
    linkedin: Optional[str] = None
    portfolio: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None

    class Config:
        from_attributes = True


class CareerPredictRequest(BaseModel):
    skills: List[str]
    cgpa: float
    interests: List[str] = []
    projects_count: int = 0
    certs_count: int = 0


class SkillGapRequest(BaseModel):
    skills: List[str]
    target_career: str


class RoadmapRequest(BaseModel):
    target_career: str
    missing_skills: List[str]
    total_weeks: int = 12


class InterviewRequest(BaseModel):
    career: str
    question_type: Optional[str] = None  # Technical/HR/MCQ
    difficulty: Optional[str] = None     # Easy/Medium/Hard
    count: int = 10


class PlacementScoreRequest(BaseModel):
    skills: List[str]
    cgpa: float
    projects_count: int = 0
    certs_count: int = 0
    has_resume: bool = False
    soft_skills: List[str] = []
