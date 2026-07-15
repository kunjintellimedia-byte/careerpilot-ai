import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.recommendation import Roadmap, Analytics
from models.profile import Profile
from models.resume import Resume
from schemas import (
    CareerPredictRequest, SkillGapRequest, RoadmapRequest,
    InterviewRequest, PlacementScoreRequest
)
from utils.auth import get_current_user
from ai.career_predictor import predict_careers
from ai.skill_gap_analyzer import analyze_skill_gap, get_available_careers
from ai.roadmap_generator import generate_roadmap
from ai.interview_prep import get_interview_questions
from ai.placement_score import calculate_placement_score
from ai.recommendation import get_recommendations

router = APIRouter(prefix="/ai", tags=["AI Modules"])


def _log_event(db: Session, user_id: int, event_type: str, data: dict):
    """Log AI usage event for analytics."""
    event = Analytics(user_id=user_id, event_type=event_type, data=json.dumps(data))
    db.add(event)
    db.commit()


def _get_user_skills(user: User, db: Session) -> list:
    """Aggregate user skills from profile."""
    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
    if not profile:
        return []
    
    def safe_json(data):
        try:
            return json.loads(data) if data else []
        except Exception:
            return []
    
    return list(set(
        safe_json(profile.programming_languages) +
        safe_json(profile.frameworks) +
        safe_json(profile.databases) +
        safe_json(profile.cloud_skills)
    ))


@router.post("/predict-career")
def predict_career(
    payload: CareerPredictRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = predict_careers(
        skills=payload.skills,
        cgpa=payload.cgpa,
        interests=payload.interests,
        projects_count=payload.projects_count,
        certs_count=payload.certs_count
    )
    _log_event(db, current_user.id, "career_prediction", {"top_career": result.get("top_career")})
    return result


@router.post("/skill-gap")
def skill_gap_analysis(
    payload: SkillGapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = analyze_skill_gap(
        student_skills=payload.skills,
        target_career=payload.target_career
    )
    _log_event(db, current_user.id, "skill_gap", {
        "career": payload.target_career,
        "readiness": result.get("readiness_percentage")
    })
    return result


@router.post("/generate-roadmap")
def create_roadmap(
    payload: RoadmapRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = generate_roadmap(
        target_career=payload.target_career,
        missing_skills=payload.missing_skills,
        total_weeks=payload.total_weeks
    )
    
    # Save roadmap to DB
    roadmap = Roadmap(
        user_id=current_user.id,
        career_target=payload.target_career,
        total_weeks=payload.total_weeks,
        weeks_data=json.dumps(result["weeks"]),
        progress_percent=0.0
    )
    db.add(roadmap)
    db.commit()
    
    _log_event(db, current_user.id, "roadmap_generated", {"career": payload.target_career})
    return result


@router.get("/roadmap")
def get_latest_roadmap(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    roadmap = (
        db.query(Roadmap)
        .filter(Roadmap.user_id == current_user.id)
        .order_by(Roadmap.created_at.desc())
        .first()
    )
    if not roadmap:
        return {"has_roadmap": False}
    
    return {
        "has_roadmap": True,
        "id": roadmap.id,
        "career_target": roadmap.career_target,
        "total_weeks": roadmap.total_weeks,
        "progress_percent": roadmap.progress_percent,
        "weeks": json.loads(roadmap.weeks_data) if roadmap.weeks_data else [],
        "created_at": roadmap.created_at,
    }


@router.get("/interview-questions")
def interview_questions(
    career: str,
    question_type: Optional[str] = None,
    difficulty: Optional[str] = None,
    count: int = 10,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = get_interview_questions(
        career=career,
        question_type=question_type,
        difficulty=difficulty,
        count=count
    )
    _log_event(db, current_user.id, "interview_prep", {"career": career})
    return result


@router.post("/placement-score")
def placement_score(
    payload: PlacementScoreRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    result = calculate_placement_score(
        skills=payload.skills,
        cgpa=payload.cgpa,
        projects_count=payload.projects_count,
        certs_count=payload.certs_count,
        has_resume=payload.has_resume,
        soft_skills=payload.soft_skills
    )
    _log_event(db, current_user.id, "placement_score", {"score": result.get("total_score")})
    return result


@router.get("/auto-analyze")
def auto_analyze(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Auto-analyze using profile data. One-click analysis for dashboard."""
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
    
    if not profile:
        return {"error": "Please complete your profile first"}
    
    def safe_json(data):
        try:
            return json.loads(data) if data else []
        except Exception:
            return []
    
    profile_skills = list(set(
        safe_json(profile.programming_languages) +
        safe_json(profile.frameworks) +
        safe_json(profile.databases) +
        safe_json(profile.cloud_skills)
    ))
    
    resume_skills = safe_json(resume.extracted_skills) if resume else []
    all_skills = list(set(profile_skills + resume_skills))
    
    cgpa = profile.cgpa or 6.5
    career_goal = profile.career_goal or "Full Stack Developer"
    soft_skills = safe_json(profile.soft_skills)
    
    # Run all AI modules
    career_result = predict_careers(skills=all_skills, cgpa=cgpa, interests=safe_json(profile.interests))
    gap_result = analyze_skill_gap(all_skills, career_goal)
    score_result = calculate_placement_score(
        skills=all_skills, cgpa=cgpa,
        projects_count=0, certs_count=0,
        has_resume=resume is not None,
        soft_skills=soft_skills
    )
    
    missing_skills = [ms["skill"] for ms in gap_result.get("missing_skills", [])]
    rec_result = get_recommendations(all_skills, missing_skills[:5], career_goal)
    
    return {
        "skills": all_skills,
        "career_predictions": career_result,
        "skill_gap": gap_result,
        "placement_score": score_result,
        "recommendations": rec_result,
    }


@router.get("/careers")
def list_careers():
    """Return all supported careers."""
    return {"careers": get_available_careers()}
