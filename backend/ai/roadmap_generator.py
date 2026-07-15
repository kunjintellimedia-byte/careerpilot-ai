"""
Roadmap Generator — AI Module
Expert System using Backward Chaining to generate week-wise learning roadmaps.
Goal: career_ready → decompose into weekly skill milestones.
"""
import os
import math
from typing import Dict, List, Any
import pandas as pd

DATASETS_DIR = os.path.join(os.path.dirname(__file__), "../../datasets")

# Knowledge base: skill → estimated learning hours
SKILL_HOURS_KB = {
    "Python": 40, "Java": 50, "JavaScript": 45, "TypeScript": 25, "C++": 60,
    "React": 35, "Vue.js": 30, "Angular": 40, "Node.js": 35, "Django": 30,
    "FastAPI": 20, "Spring Boot": 45, "Flutter": 40,
    "SQL": 25, "PostgreSQL": 20, "MongoDB": 20, "Redis": 15,
    "Docker": 20, "Kubernetes": 35, "AWS": 50, "Terraform": 30,
    "Machine Learning": 60, "Deep Learning": 70, "NLP": 50, "TensorFlow": 40,
    "PyTorch": 40, "Scikit-learn": 25, "Pandas": 15, "NumPy": 10,
    "Git": 10, "Linux": 20, "Bash Scripting": 15, "CI/CD": 20,
    "Networking": 40, "Ethical Hacking": 60, "Cryptography": 30,
    "Statistics": 40, "Data Visualization": 20,
}

# Dependency graph: skill → prerequisites
SKILL_DEPENDENCIES = {
    "React": ["JavaScript", "HTML", "CSS"],
    "Django": ["Python", "SQL"],
    "FastAPI": ["Python", "REST API"],
    "Node.js": ["JavaScript"],
    "TypeScript": ["JavaScript"],
    "Machine Learning": ["Python", "Statistics", "NumPy", "Pandas"],
    "Deep Learning": ["Machine Learning", "Python"],
    "NLP": ["Python", "Machine Learning"],
    "TensorFlow": ["Python", "Machine Learning"],
    "PyTorch": ["Python", "Machine Learning"],
    "Kubernetes": ["Docker", "Linux"],
    "Terraform": ["Linux", "AWS"],
    "CI/CD": ["Git", "Docker"],
    "Docker": ["Linux"],
    "AWS": ["Linux", "Networking"],
    "Ethical Hacking": ["Networking", "Linux"],
    "Scikit-learn": ["Python", "NumPy", "Pandas"],
}


def _topological_sort(skills: List[str]) -> List[str]:
    """
    Backward chaining with topological sort to order learning by dependencies.
    Ensures prerequisites are learned before dependent skills.
    """
    visited = set()
    result = []
    
    def dfs(skill):
        if skill in visited:
            return
        visited.add(skill)
        # Visit prerequisites first (backward chaining)
        for prereq in SKILL_DEPENDENCIES.get(skill, []):
            if prereq in skills or prereq not in visited:
                dfs(prereq)
        result.append(skill)
    
    for skill in skills:
        dfs(skill)
    
    # Filter to only include requested skills (not auto-added prerequisites)
    requested_set = set(skills)
    return [s for s in result if s in requested_set]


def _assign_weeks(skills: List[str], total_weeks: int) -> List[Dict]:
    """
    Assign skills to weeks based on estimated learning hours.
    Each week = ~10 hours of learning.
    """
    HOURS_PER_WEEK = 10
    ordered_skills = _topological_sort(skills)
    
    weeks = []
    current_week = 1
    current_week_hours = 0
    current_week_skills = []
    
    for skill in ordered_skills:
        skill_hours = SKILL_HOURS_KB.get(skill, 15)
        weeks_needed = max(1, math.ceil(skill_hours / HOURS_PER_WEEK))
        
        for w in range(weeks_needed):
            if current_week > total_weeks:
                break
            
            current_week_skills.append(skill if w == 0 else f"{skill} (continued)")
            current_week_hours += min(HOURS_PER_WEEK, skill_hours - w * HOURS_PER_WEEK)
            
            if current_week_hours >= HOURS_PER_WEEK or w == weeks_needed - 1:
                weeks.append({
                    "week": current_week,
                    "skills": current_week_skills.copy(),
                    "hours": current_week_hours,
                    "status": "pending",
                    "milestone": _generate_milestone(current_week, current_week_skills),
                    "resources": _get_week_resources(current_week_skills),
                })
                current_week += 1
                current_week_skills = []
                current_week_hours = 0
                
                if current_week > total_weeks:
                    break
    
    # If we have weeks left, pad with review/project work
    for w in range(current_week, total_weeks + 1):
        weeks.append({
            "week": w,
            "skills": ["Review & Practice", "Build Projects"],
            "hours": 10,
            "status": "pending",
            "milestone": f"Week {w}: Consolidation & Project Building",
            "resources": ["Practice problems", "Build a project using learned skills"],
        })
    
    return weeks[:total_weeks]


def _generate_milestone(week: int, skills: List[str]) -> str:
    """Generate a milestone description for the week."""
    skill_names = [s.replace(" (continued)", "") for s in skills[:2]]
    if len(skill_names) == 1:
        return f"Week {week}: Complete {skill_names[0]} basics and build a small project"
    return f"Week {week}: Master {' & '.join(skill_names)}"


def _get_week_resources(skills: List[str]) -> List[str]:
    """Get resources for skills in this week."""
    resources = []
    resource_map = {
        "Python": "https://docs.python.org/3/tutorial/",
        "JavaScript": "https://javascript.info/",
        "React": "https://react.dev/learn",
        "Machine Learning": "https://www.kaggle.com/learn",
        "SQL": "https://sqlzoo.net/",
        "Docker": "https://docs.docker.com/get-started/",
        "AWS": "https://aws.amazon.com/getting-started/",
        "Git": "https://git-scm.com/book/en/v2",
    }
    for skill in skills:
        clean_skill = skill.replace(" (continued)", "")
        if clean_skill in resource_map:
            resources.append(f"{clean_skill}: {resource_map[clean_skill]}")
    if not resources:
        resources.append("Search official documentation for each skill")
    return resources


def generate_roadmap(
    target_career: str,
    missing_skills: List[str],
    total_weeks: int = 12
) -> Dict[str, Any]:
    """
    Main roadmap generation function.
    Uses Expert System with Backward Chaining to create a week-wise plan.
    
    Goal: career_ready(target_career)
    Backward chain: identify missing skills → order by dependency → assign to weeks
    """
    if not missing_skills:
        return {
            "target_career": target_career,
            "total_weeks": total_weeks,
            "message": "You already have all required skills! Focus on projects and interview prep.",
            "weeks": [],
            "summary": {
                "total_skills_to_learn": 0,
                "estimated_hours": 0,
                "completion_date": "You're ready!",
            }
        }
    
    # Limit to most important missing skills
    skills_to_learn = missing_skills[:total_weeks]
    
    # Generate week-wise plan using backward chaining
    weeks = _assign_weeks(skills_to_learn, total_weeks)
    
    # Calculate estimates
    total_hours = sum(SKILL_HOURS_KB.get(s, 15) for s in missing_skills)
    
    # Determine phase labels
    phase_size = max(1, total_weeks // 3)
    for week_data in weeks:
        w = week_data["week"]
        if w <= phase_size:
            week_data["phase"] = "Foundation"
            week_data["phase_color"] = "#3b82f6"
        elif w <= phase_size * 2:
            week_data["phase"] = "Development"
            week_data["phase_color"] = "#8b5cf6"
        else:
            week_data["phase"] = "Advanced"
            week_data["phase_color"] = "#06b6d4"
    
    return {
        "target_career": target_career,
        "total_weeks": total_weeks,
        "weeks": weeks,
        "summary": {
            "total_skills_to_learn": len(missing_skills),
            "estimated_total_hours": total_hours,
            "hours_per_week": 10,
            "phases": ["Foundation", "Development", "Advanced"],
        }
    }
