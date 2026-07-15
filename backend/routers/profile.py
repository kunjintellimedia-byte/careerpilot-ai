import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.profile import Profile
from schemas import ProfileCreate, ProfileResponse
from utils.auth import get_current_user

router = APIRouter(prefix="/profile", tags=["Profile"])


def _serialize_list(data) -> Optional[str]:
    """Serialize list to JSON string for DB storage."""
    if data is None:
        return None
    return json.dumps(data)


def _deserialize_list(data) -> list:
    """Deserialize JSON string from DB to list."""
    if not data:
        return []
    try:
        return json.loads(data)
    except Exception:
        return []


def _profile_to_response(profile: Profile) -> dict:
    """Convert Profile ORM object to response dict."""
    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": profile.name,
        "phone": profile.phone,
        "college": profile.college,
        "branch": profile.branch,
        "semester": profile.semester,
        "cgpa": profile.cgpa,
        "programming_languages": _deserialize_list(profile.programming_languages),
        "frameworks": _deserialize_list(profile.frameworks),
        "databases": _deserialize_list(profile.databases),
        "cloud_skills": _deserialize_list(profile.cloud_skills),
        "soft_skills": _deserialize_list(profile.soft_skills),
        "career_goal": profile.career_goal,
        "interests": _deserialize_list(profile.interests),
        "github": profile.github,
        "linkedin": profile.linkedin,
        "portfolio": profile.portfolio,
        "avatar_url": profile.avatar_url,
        "bio": profile.bio,
    }


@router.get("/me")
def get_my_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return {
        "user": {"id": current_user.id, "email": current_user.email, "role": current_user.role},
        "profile": _profile_to_response(profile)
    }


@router.put("/me")
def update_my_profile(
    payload: ProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    if not profile:
        profile = Profile(user_id=current_user.id)
        db.add(profile)
    
    profile.name = payload.name
    profile.phone = payload.phone
    profile.college = payload.college
    profile.branch = payload.branch
    profile.semester = payload.semester
    profile.cgpa = payload.cgpa
    profile.programming_languages = _serialize_list(payload.programming_languages)
    profile.frameworks = _serialize_list(payload.frameworks)
    profile.databases = _serialize_list(payload.databases)
    profile.cloud_skills = _serialize_list(payload.cloud_skills)
    profile.soft_skills = _serialize_list(payload.soft_skills)
    profile.career_goal = payload.career_goal
    profile.interests = _serialize_list(payload.interests)
    profile.github = payload.github
    profile.linkedin = payload.linkedin
    profile.portfolio = payload.portfolio
    profile.bio = payload.bio
    
    db.commit()
    db.refresh(profile)
    
    return {"message": "Profile updated successfully", "profile": _profile_to_response(profile)}


@router.get("/skills-summary")
def get_skills_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Return aggregated skills from profile for AI modules."""
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        return {"skills": [], "total": 0}
    
    all_skills = (
        _deserialize_list(profile.programming_languages) +
        _deserialize_list(profile.frameworks) +
        _deserialize_list(profile.databases) +
        _deserialize_list(profile.cloud_skills)
    )
    unique_skills = list(set(all_skills))
    
    return {
        "skills": unique_skills,
        "total": len(unique_skills),
        "cgpa": profile.cgpa or 0,
        "career_goal": profile.career_goal,
        "soft_skills": _deserialize_list(profile.soft_skills),
    }
