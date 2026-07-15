from sqlalchemy import Column, Integer, String, Text, DateTime, Float
from sqlalchemy.sql import func
from database import Base


class Career(Base):
    __tablename__ = "careers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)
    avg_salary_lpa = Column(Float, nullable=True)
    demand_level = Column(String, nullable=True)  # High/Medium/Low
    growth_rate = Column(String, nullable=True)
    icon = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    category = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CareerSkill(Base):
    __tablename__ = "career_skills"

    id = Column(Integer, primary_key=True, index=True)
    career_name = Column(String, nullable=False)
    skill_name = Column(String, nullable=False)
    importance = Column(Integer, default=3)  # 1-5
    category = Column(String, nullable=True)


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    tech_stack = Column(Text, nullable=True)
    difficulty = Column(String, nullable=True)
    career = Column(String, nullable=True)
    github_topic = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    platform = Column(String, nullable=True)
    url = Column(String, nullable=True)
    skill = Column(String, nullable=True)
    duration_hours = Column(Integer, nullable=True)
    level = Column(String, nullable=True)
    is_free = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Certificate(Base):
    __tablename__ = "certificates"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    provider = Column(String, nullable=True)
    url = Column(String, nullable=True)
    skill = Column(String, nullable=True)
    level = Column(String, nullable=True)
    cost_usd = Column(Float, nullable=True)
    validity_years = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class InterviewQuestion(Base):
    __tablename__ = "interview_questions"

    id = Column(Integer, primary_key=True, index=True)
    career = Column(String, nullable=False)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=True)
    type = Column(String, nullable=True)   # Technical/HR/MCQ/Coding
    difficulty = Column(String, nullable=True)  # Easy/Medium/Hard
    created_at = Column(DateTime(timezone=True), server_default=func.now())
