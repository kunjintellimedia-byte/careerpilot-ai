from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
import json

from database import get_db
from models.user import User as UserModel
from models.career import Career, Course, Certificate, Project
from utils.auth import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/users")
def list_users(
    page: int = 1,
    limit: int = 20,
    search: Optional[str] = None,
    _: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    query = db.query(UserModel)
    if search:
        query = query.filter(UserModel.email.ilike(f"%{search}%"))
    
    total = query.count()
    users = query.offset((page - 1) * limit).limit(limit).all()
    
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "users": [
            {
                "id": u.id,
                "email": u.email,
                "role": u.role,
                "is_active": u.is_active,
                "created_at": u.created_at,
                "name": u.profile.name if u.profile else None,
                "college": u.profile.college if u.profile else None,
            }
            for u in users
        ]
    }


@router.put("/users/{user_id}/deactivate")
def deactivate_user(
    user_id: int,
    _: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = False
    db.commit()
    return {"message": f"User {user_id} deactivated"}


@router.put("/users/{user_id}/activate")
def activate_user(
    user_id: int,
    _: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_active = True
    db.commit()
    return {"message": f"User {user_id} activated"}


@router.get("/stats")
def admin_stats(
    _: UserModel = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    from models.resume import Resume
    from models.recommendation import Analytics
    from models.recommendation import Roadmap
    
    return {
        "total_users": db.query(UserModel).count(),
        "active_users": db.query(UserModel).filter(UserModel.is_active == True).count(),
        "total_resumes": db.query(Resume).count(),
        "total_roadmaps": db.query(Roadmap).count(),
        "total_ai_calls": db.query(Analytics).count(),
    }
