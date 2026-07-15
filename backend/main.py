"""
CareerPilot AI — FastAPI Backend
Know your future before you graduate.
"""
import os
import csv
import json
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import settings
from database import create_tables, SessionLocal
from routers import auth, profile, resume, ai_router, recommendations, analytics, admin


def seed_database():
    """Seed the database with initial data from CSV datasets."""
    db = SessionLocal()
    try:
        from models.career import Career, CareerSkill, Course, Certificate, Project, InterviewQuestion
        
        datasets_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../datasets"))
        
        # Seed CareerSkills
        if db.query(CareerSkill).count() == 0:
            career_skills_path = os.path.join(datasets_dir, "career_skills.csv")
            if os.path.exists(career_skills_path):
                with open(career_skills_path, newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        cs = CareerSkill(
                            career_name=row['career'],
                            skill_name=row['skill'],
                            importance=int(row['importance']),
                            category=row['category']
                        )
                        db.add(cs)
                db.commit()
                print(f"✅ Seeded CareerSkills")
        
        # Seed Courses
        if db.query(Course).count() == 0:
            courses_path = os.path.join(datasets_dir, "courses.csv")
            if os.path.exists(courses_path):
                with open(courses_path, newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        c = Course(
                            title=row['title'],
                            platform=row['platform'],
                            url=row['url'],
                            skill=row['skill'],
                            duration_hours=int(row['duration_hours']),
                            level=row['level'],
                            is_free=row['is_free']
                        )
                        db.add(c)
                db.commit()
                print(f"✅ Seeded Courses")
        
        # Seed Certificates
        if db.query(Certificate).count() == 0:
            certs_path = os.path.join(datasets_dir, "certificates.csv")
            if os.path.exists(certs_path):
                with open(certs_path, newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        cert = Certificate(
                            title=row['title'],
                            provider=row['provider'],
                            url=row['url'],
                            skill=row['skill'],
                            level=row['level'],
                            cost_usd=float(row['cost_usd']),
                            validity_years=int(row['validity_years'])
                        )
                        db.add(cert)
                db.commit()
                print(f"✅ Seeded Certificates")
        
        # Seed Projects
        if db.query(Project).count() == 0:
            projects_path = os.path.join(datasets_dir, "projects.csv")
            if os.path.exists(projects_path):
                with open(projects_path, newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        p = Project(
                            title=row['title'],
                            description=row['description'],
                            tech_stack=row['tech_stack'],
                            difficulty=row['difficulty'],
                            career=row['career'],
                            github_topic=row['github_topic']
                        )
                        db.add(p)
                db.commit()
                print(f"✅ Seeded Projects")
        
        # Seed InterviewQuestions
        if db.query(InterviewQuestion).count() == 0:
            iq_path = os.path.join(datasets_dir, "interview_questions.csv")
            if os.path.exists(iq_path):
                with open(iq_path, newline='', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        q = InterviewQuestion(
                            career=row['career'],
                            question=row['question'],
                            answer=row['answer'],
                            type=row['type'],
                            difficulty=row['difficulty']
                        )
                        db.add(q)
                db.commit()
                print(f"✅ Seeded InterviewQuestions")
        
        # Create default admin user
        from models.user import User
        from models.profile import Profile
        from utils.auth import hash_password
        
        admin_user = db.query(User).filter(User.email == "admin@careerpilot.ai").first()
        if not admin_user:
            admin_user = User(
                email="admin@careerpilot.ai",
                hashed_password=hash_password("Admin@123"),
                role="admin",
                is_active=True,
                is_verified=True
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            admin_profile = Profile(user_id=admin_user.id, name="Admin")
            db.add(admin_profile)
            db.commit()
            print("✅ Created admin user: admin@careerpilot.ai / Admin@123")
    
    except Exception as e:
        print(f"⚠️ Seeding error: {e}")
        db.rollback()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""
    print(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    
    # Create DB tables
    create_tables()
    print("✅ Database tables created")
    
    # Seed data
    seed_database()
    
    # Create upload directory
    os.makedirs("./uploads", exist_ok=True)
    
    yield
    
    print("👋 Shutting down CareerPilot AI")


# Initialize FastAPI app
app = FastAPI(
    title="CareerPilot AI",
    description="AI-powered Career Roadmap & Skill Gap Analyzer",
    version=settings.app_version,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(resume.router)
app.include_router(ai_router.router)
app.include_router(recommendations.router)
app.include_router(analytics.router)
app.include_router(admin.router)

# Static files for uploads
if os.path.exists("./uploads"):
    app.mount("/uploads", StaticFiles(directory="./uploads"), name="uploads")


@app.get("/")
def root():
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "tagline": "Know your future before you graduate.",
        "docs": "/api/docs",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy", "version": settings.app_version}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
