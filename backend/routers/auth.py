from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.profile import Profile
from schemas import UserRegister, UserLogin, TokenResponse, ForgotPasswordRequest, ResetPasswordRequest
from utils.auth import hash_password, verify_password, create_access_token, generate_reset_token, decode_token
import json

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    # Check if email already exists
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists"
        )
    
    # Create user
    user = User(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role="student",
        is_active=True,
        is_verified=False
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create empty profile
    profile = Profile(user_id=user.id, name=payload.name)
    db.add(profile)
    db.commit()
    
    # Generate token
    token = create_access_token({"sub": str(user.id), "role": user.role})
    
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        email=user.email,
        role=user.role,
        name=payload.name
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account has been deactivated"
        )
    
    token = create_access_token({"sub": str(user.id), "role": user.role})
    
    name = None
    if user.profile:
        name = user.profile.name
    
    return TokenResponse(
        access_token=token,
        user_id=user.id,
        email=user.email,
        role=user.role,
        name=name
    )


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user:
        # Don't reveal if email exists
        return {"message": "If this email exists, a reset link has been sent."}
    
    reset_token = generate_reset_token(payload.email)
    user.reset_token = reset_token
    db.commit()
    
    # In production, send email. For demo, return token directly.
    return {
        "message": "Password reset token generated",
        "reset_token": reset_token,  # Remove in production
        "note": "In production, this token would be emailed to you"
    }


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    try:
        token_data = decode_token(payload.token)
        email = token_data.get("sub")
        token_type = token_data.get("type")
        
        if token_type != "reset":
            raise HTTPException(status_code=400, detail="Invalid reset token")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
    
    user = db.query(User).filter(User.email == email).first()
    if not user or user.reset_token != payload.token:
        raise HTTPException(status_code=400, detail="Invalid reset token")
    
    user.hashed_password = hash_password(payload.new_password)
    user.reset_token = None
    db.commit()
    
    return {"message": "Password reset successfully"}
