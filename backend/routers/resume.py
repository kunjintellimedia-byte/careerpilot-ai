import os
import json
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.resume import Resume
from utils.auth import get_current_user
from utils.pdf_parser import extract_text_from_pdf, clean_text
from ai.resume_parser import parse_resume
from config import settings

router = APIRouter(prefix="/resume", tags=["Resume"])

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Read file content
    file_bytes = await file.read()
    
    if len(file_bytes) > settings.max_file_size:
        raise HTTPException(status_code=413, detail="File too large. Max size is 10MB")
    
    # Save file
    file_name = f"user_{current_user.id}_resume.pdf"
    file_path = os.path.join(UPLOAD_DIR, file_name)
    with open(file_path, "wb") as f:
        f.write(file_bytes)
    
    # Extract text from PDF
    raw_text = extract_text_from_pdf(file_bytes)
    cleaned_text = clean_text(raw_text)
    
    # Parse resume using NLP
    parsed = parse_resume(cleaned_text)
    
    # Store in DB
    resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
    if not resume:
        resume = Resume(user_id=current_user.id)
        db.add(resume)
    
    resume.file_name = file.filename
    resume.file_path = file_path
    resume.extracted_text = cleaned_text[:5000]  # Store first 5000 chars
    resume.extracted_skills = json.dumps(parsed["skills"])
    resume.extracted_education = json.dumps(parsed["education"])
    resume.extracted_experience = json.dumps(parsed["experience"])
    resume.extracted_projects = json.dumps(parsed["projects"])
    resume.extracted_certs = json.dumps(parsed["certificates"])
    resume.parsed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(resume)
    
    return {
        "message": "Resume uploaded and parsed successfully",
        "file_name": file.filename,
        "parsed": {
            "skills": parsed["skills"],
            "skills_count": len(parsed["skills"]),
            "education": parsed["education"],
            "experience": parsed["experience"],
            "projects": parsed["projects"],
            "certificates": parsed["certificates"],
        }
    }


@router.get("/parsed")
def get_parsed_resume(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
    if not resume:
        return {"has_resume": False, "message": "No resume uploaded yet"}
    
    def safe_json(data):
        try:
            return json.loads(data) if data else []
        except Exception:
            return []
    
    return {
        "has_resume": True,
        "file_name": resume.file_name,
        "parsed_at": resume.parsed_at,
        "skills": safe_json(resume.extracted_skills),
        "education": safe_json(resume.extracted_education),
        "experience": safe_json(resume.extracted_experience),
        "projects": safe_json(resume.extracted_projects),
        "certificates": safe_json(resume.extracted_certs),
    }


@router.delete("/")
def delete_resume(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    resume = db.query(Resume).filter(Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="No resume found")
    
    # Delete file
    if os.path.exists(resume.file_path):
        os.remove(resume.file_path)
    
    db.delete(resume)
    db.commit()
    
    return {"message": "Resume deleted successfully"}
