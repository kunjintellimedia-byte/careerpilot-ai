from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
import json

from database import get_db
from models.user import User
from models.recommendation import Analytics
from models.recommendation import Roadmap
from utils.auth import get_current_user, get_current_admin

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard")
def get_analytics_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Return analytics data for the user's dashboard."""
    events = (
        db.query(Analytics)
        .filter(Analytics.user_id == current_user.id)
        .order_by(Analytics.created_at.desc())
        .all()
    )
    
    # Recent activity
    recent_activity = []
    for event in events[:10]:
        event_data = json.loads(event.data) if event.data else {}
        recent_activity.append({
            "id": event.id,
            "event_type": event.event_type,
            "data": event_data,
            "created_at": event.created_at,
        })
    
    # Event type counts
    event_counts = {}
    for event in events:
        event_counts[event.event_type] = event_counts.get(event.event_type, 0) + 1
    
    # Latest scores from events
    latest_placement_score = None
    latest_readiness = None
    
    for event in events:
        event_data = json.loads(event.data) if event.data else {}
        if event.event_type == "placement_score" and latest_placement_score is None:
            latest_placement_score = event_data.get("score")
        if event.event_type == "skill_gap" and latest_readiness is None:
            latest_readiness = event_data.get("readiness")
    
    return {
        "total_analyses": len(events),
        "event_counts": event_counts,
        "recent_activity": recent_activity,
        "latest_placement_score": latest_placement_score,
        "latest_readiness": latest_readiness,
    }


@router.get("/admin/summary")
def get_admin_summary(
    _: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Admin analytics summary."""
    from models.user import User as UserModel
    from models.resume import Resume
    
    total_users = db.query(UserModel).count()
    total_resumes = db.query(Resume).count()
    total_events = db.query(Analytics).count()
    
    # Top careers predicted
    career_events = db.query(Analytics).filter(Analytics.event_type == "career_prediction").all()
    career_counts = {}
    for ev in career_events:
        data = json.loads(ev.data) if ev.data else {}
        career = data.get("top_career", "Unknown")
        career_counts[career] = career_counts.get(career, 0) + 1
    
    top_careers = sorted(career_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    
    return {
        "total_users": total_users,
        "total_resumes": total_resumes,
        "total_ai_analyses": total_events,
        "top_predicted_careers": [{"career": c, "count": n} for c, n in top_careers],
    }
