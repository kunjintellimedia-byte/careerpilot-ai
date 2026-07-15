"""
Placement Score Calculator — AI Module
Uses Bayesian Probability to calculate placement readiness score.
P(placed | features) calculated using weighted scoring with probabilistic reasoning.
"""
from typing import Dict, List, Any


# ─── BAYESIAN WEIGHT DEFINITIONS ──────────────────────────────────────────────
# Based on historical placement data analysis

PLACEMENT_WEIGHTS = {
    "skills": 0.35,        # Technical skill strength
    "projects": 0.25,      # Project portfolio
    "cgpa": 0.15,          # Academic performance
    "certificates": 0.15,  # Certifications
    "resume": 0.10,        # Resume quality
}

# Soft skills that boost placement probability
SOFT_SKILL_BOOST = {
    "communication": 3.0,
    "leadership": 2.5,
    "teamwork": 2.0,
    "problem solving": 2.5,
    "critical thinking": 2.0,
    "time management": 1.5,
    "adaptability": 1.5,
    "creativity": 1.5,
}

# Skill tier weights (more valuable skills score higher)
SKILL_TIER = {
    "tier1": {  # High demand, high salary
        "Machine Learning", "Deep Learning", "NLP", "TensorFlow", "PyTorch",
        "Kubernetes", "AWS", "Azure", "GCP", "Terraform", "Docker",
        "React", "Node.js", "Python", "Solidity", "Flutter",
    },
    "tier2": {  # Good demand
        "JavaScript", "TypeScript", "Java", "SQL", "PostgreSQL",
        "Django", "FastAPI", "Spring Boot", "Git", "Linux", "CI/CD",
        "Pandas", "NumPy", "Scikit-learn", "MongoDB",
    },
    "tier3": {  # Basic skills
        "HTML", "CSS", "Excel", "PowerPoint", "Networking",
    }
}


def _compute_skill_score(skills: List[str]) -> float:
    """
    Compute skill score using tiered Bayesian prior.
    Higher tier skills carry more weight.
    """
    if not skills:
        return 0.0
    
    skills_set = {s.lower() for s in skills}
    score = 0.0
    
    for skill in skills:
        skill_lower = skill.lower()
        if any(skill_lower == t.lower() for t in SKILL_TIER["tier1"]):
            score += 3.0
        elif any(skill_lower == t.lower() for t in SKILL_TIER["tier2"]):
            score += 2.0
        elif any(skill_lower == t.lower() for t in SKILL_TIER["tier3"]):
            score += 1.0
        else:
            score += 1.5  # Unknown but listed skill
    
    # Normalize: max score for 15+ skills = 100
    normalized = min(100, (score / (15 * 3)) * 100)
    return round(normalized, 1)


def _compute_projects_score(projects_count: int) -> float:
    """
    Rule-based project scoring:
    RULE: IF projects >= 5 THEN score = 100
    RULE: IF projects >= 3 THEN score = 80
    RULE: IF projects >= 2 THEN score = 60
    RULE: IF projects == 1 THEN score = 40
    RULE: IF projects == 0 THEN score = 0
    """
    if projects_count >= 5:
        return 100.0
    elif projects_count >= 3:
        return 80.0
    elif projects_count >= 2:
        return 60.0
    elif projects_count == 1:
        return 40.0
    return 0.0


def _compute_cgpa_score(cgpa: float) -> float:
    """
    CGPA scoring with threshold rules:
    RULE: IF cgpa >= 9.0 THEN score = 100
    RULE: IF cgpa >= 8.0 THEN score = 85
    RULE: IF cgpa >= 7.0 THEN score = 70
    RULE: IF cgpa >= 6.0 THEN score = 50
    RULE: IF cgpa >= 5.0 THEN score = 30
    RULE: IF cgpa < 5.0 THEN score = 10
    """
    if cgpa >= 9.0:
        return 100.0
    elif cgpa >= 8.0:
        return 85.0
    elif cgpa >= 7.0:
        return 70.0
    elif cgpa >= 6.0:
        return 50.0
    elif cgpa >= 5.0:
        return 30.0
    return 10.0


def _compute_certs_score(certs_count: int) -> float:
    """Certification score with diminishing returns."""
    if certs_count >= 4:
        return 100.0
    elif certs_count == 3:
        return 85.0
    elif certs_count == 2:
        return 65.0
    elif certs_count == 1:
        return 40.0
    return 0.0


def _compute_soft_skills_boost(soft_skills: List[str]) -> float:
    """Calculate boost from soft skills."""
    if not soft_skills:
        return 0.0
    boost = 0.0
    for skill in soft_skills:
        skill_lower = skill.lower()
        for key, val in SOFT_SKILL_BOOST.items():
            if key in skill_lower or skill_lower in key:
                boost += val
                break
        else:
            boost += 1.0
    return min(10.0, boost)  # Cap boost at 10 points


def calculate_placement_score(
    skills: List[str],
    cgpa: float,
    projects_count: int = 0,
    certs_count: int = 0,
    has_resume: bool = False,
    soft_skills: List[str] = []
) -> Dict[str, Any]:
    """
    Calculate Bayesian placement readiness score.
    P(placed | skills, cgpa, projects, certs, resume) 
    = Σ weight_i × P(placed | feature_i)
    """
    # Component scores
    skill_score = _compute_skill_score(skills)
    projects_score = _compute_projects_score(projects_count)
    cgpa_score = _compute_cgpa_score(cgpa)
    certs_score = _compute_certs_score(certs_count)
    resume_score = 80.0 if has_resume else 20.0
    
    # Weighted Bayesian combination
    total_score = (
        PLACEMENT_WEIGHTS["skills"] * skill_score +
        PLACEMENT_WEIGHTS["projects"] * projects_score +
        PLACEMENT_WEIGHTS["cgpa"] * cgpa_score +
        PLACEMENT_WEIGHTS["certificates"] * certs_score +
        PLACEMENT_WEIGHTS["resume"] * resume_score
    )
    
    # Soft skills boost
    soft_boost = _compute_soft_skills_boost(soft_skills)
    total_score = min(100, total_score + soft_boost)
    total_score = round(total_score, 1)
    
    # Determine placement tier
    if total_score >= 80:
        tier = "Highly Likely to be Placed"
        color = "#22c55e"
    elif total_score >= 60:
        tier = "Good Placement Chances"
        color = "#84cc16"
    elif total_score >= 40:
        tier = "Moderate Chances"
        color = "#eab308"
    else:
        tier = "Needs Improvement"
        color = "#ef4444"
    
    # Generate insights
    insights = []
    if skill_score < 50:
        insights.append("Learn 3-5 more in-demand technical skills")
    if projects_score < 60:
        insights.append("Build more portfolio projects (aim for 3+)")
    if cgpa_score < 70:
        insights.append("Focus on improving academic performance")
    if certs_score < 40:
        insights.append("Get industry certifications (AWS, Google, etc.)")
    if not has_resume:
        insights.append("Create and upload a professional resume")
    if not soft_skills:
        insights.append("Develop communication and leadership skills")
    
    return {
        "total_score": total_score,
        "tier": tier,
        "tier_color": color,
        "breakdown": {
            "skills": {"score": skill_score, "weight": int(PLACEMENT_WEIGHTS["skills"] * 100)},
            "projects": {"score": projects_score, "weight": int(PLACEMENT_WEIGHTS["projects"] * 100)},
            "cgpa": {"score": cgpa_score, "weight": int(PLACEMENT_WEIGHTS["cgpa"] * 100)},
            "certificates": {"score": certs_score, "weight": int(PLACEMENT_WEIGHTS["certificates"] * 100)},
            "resume": {"score": resume_score, "weight": int(PLACEMENT_WEIGHTS["resume"] * 100)},
        },
        "soft_skills_boost": round(soft_boost, 1),
        "insights": insights,
        "probability_placed": round(total_score / 100, 3)
    }
