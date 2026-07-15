from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.career import Course, Certificate, Project
from models.recommendation import Recommendation
from utils.auth import get_current_user
from ai.recommendation import get_recommendations
from ai.skill_gap_analyzer import analyze_skill_gap
import json

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


def _get_user_skills_and_career(user: User, db: Session):
    """Helper to get user skills and career goal."""
    from models.profile import Profile
    from models.resume import Resume
    
    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
    resume = db.query(Resume).filter(Resume.user_id == user.id).first()
    
    def safe_json(data):
        try:
            return json.loads(data) if data else []
        except Exception:
            return []
    
    profile_skills = []
    career_goal = "Full Stack Developer"
    
    if profile:
        career_goal = profile.career_goal or career_goal
        profile_skills = list(set(
            safe_json(profile.programming_languages) +
            safe_json(profile.frameworks) +
            safe_json(profile.databases) +
            safe_json(profile.cloud_skills)
        ))
    
    resume_skills = safe_json(resume.extracted_skills) if resume else []
    all_skills = list(set(profile_skills + resume_skills))
    
    return all_skills, career_goal


@router.get("/all")
def get_all_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get personalized recommendations based on skill gaps."""
    skills, career_goal = _get_user_skills_and_career(current_user, db)
    
    # Get missing skills
    gap_result = analyze_skill_gap(skills, career_goal)
    missing_skills = [ms["skill"] for ms in gap_result.get("missing_skills", [])[:10]]
    
    recommendations = get_recommendations(skills, missing_skills, career_goal, n_each=6)
    return recommendations


@router.get("/courses")
def get_course_recommendations(
    skill: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get course recommendations from database."""
    query = db.query(Course)
    if skill:
        query = query.filter(Course.skill.ilike(f"%{skill}%"))
    courses = query.limit(20).all()
    return {"courses": [c.__dict__ for c in courses]}


@router.get("/projects")
def get_project_recommendations(
    career: Optional[str] = None,
    difficulty: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get project recommendations."""
    query = db.query(Project)
    if career:
        query = query.filter(Project.career.ilike(f"%{career}%"))
    if difficulty:
        query = query.filter(Project.difficulty == difficulty)
    projects = query.limit(20).all()
    return {"projects": [p.__dict__ for p in projects]}


@router.get("/certificates")
def get_certificate_recommendations(
    skill: Optional[str] = None,
    level: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get certificate recommendations."""
    query = db.query(Certificate)
    if skill:
        query = query.filter(Certificate.skill.ilike(f"%{skill}%"))
    if level:
        query = query.filter(Certificate.level == level)
    certs = query.limit(20).all()
    return {"certificates": [c.__dict__ for c in certs]}
