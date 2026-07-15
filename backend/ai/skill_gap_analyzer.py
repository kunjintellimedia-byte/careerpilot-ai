"""
Skill Gap Analyzer — AI Module
Implements Expert System with:
- Knowledge Representation: career → required skills knowledge base
- Forward Chaining: IF skill_present THEN mark_covered (derive readiness)
- Backward Chaining: Goal = career_ready → find missing prerequisites
- Rule-Based Inference: priority scoring rules
"""
import os
from typing import Dict, List, Tuple, Any
import pandas as pd

DATASETS_DIR = os.path.join(os.path.dirname(__file__), "../../datasets")


def _load_career_skills_kb() -> Dict[str, List[Dict]]:
    """Load career skills knowledge base from dataset."""
    kb = {}
    try:
        path = os.path.join(DATASETS_DIR, "career_skills.csv")
        df = pd.read_csv(path)
        for _, row in df.iterrows():
            career = row['career']
            if career not in kb:
                kb[career] = []
            kb[career].append({
                'skill': row['skill'],
                'importance': int(row['importance']),
                'category': row['category']
            })
    except Exception as e:
        print(f"Warning: Could not load career skills KB: {e}")
    return kb


_CAREER_SKILLS_KB = _load_career_skills_kb()


# ─── FORWARD CHAINING ENGINE ──────────────────────────────────────────────────

def forward_chain_coverage(student_skills: List[str], required_skills: List[Dict]) -> Dict[str, bool]:
    """
    Forward Chaining: Starting from known facts (student_skills),
    derive coverage status for each required skill.
    
    Rules:
      RULE 1: IF student_has(skill) THEN covered(skill) = True
      RULE 2: IF NOT student_has(skill) THEN covered(skill) = False
      RULE 3: IF covered(core_skills_80%) THEN ready_for_career = True
    """
    student_skills_lower = {s.lower() for s in student_skills}
    coverage = {}
    
    for skill_entry in required_skills:
        skill_name = skill_entry['skill']
        # Rule 1 & 2: Check if student has the skill
        covered = skill_name.lower() in student_skills_lower
        # Also check partial match (e.g., "Node.js" matches "node")
        if not covered:
            for student_skill in student_skills_lower:
                if skill_name.lower() in student_skill or student_skill in skill_name.lower():
                    covered = True
                    break
        coverage[skill_name] = covered
    
    return coverage


# ─── BACKWARD CHAINING ENGINE ─────────────────────────────────────────────────

def backward_chain_prerequisites(
    goal_career: str,
    student_skills: List[str],
    kb: Dict[str, List[Dict]] = None
) -> Dict[str, Any]:
    """
    Backward Chaining: Starting from goal (career_ready),
    work backwards to find what's missing.
    
    Goal: career_ready(career)
    Sub-goals: has_skill(skill_1) AND has_skill(skill_2) AND ...
    Missing sub-goals = gaps to fill
    """
    if kb is None:
        kb = _CAREER_SKILLS_KB
    
    if goal_career not in kb:
        # Try fuzzy match
        for career in kb.keys():
            if goal_career.lower() in career.lower() or career.lower() in goal_career.lower():
                goal_career = career
                break
    
    required_skills = kb.get(goal_career, [])
    if not required_skills:
        return {"error": f"Career '{goal_career}' not found in knowledge base"}
    
    # Forward chain to get coverage
    coverage = forward_chain_coverage(student_skills, required_skills)
    
    # Backward chain: find what prevents goal from being achieved
    missing_skills = []
    covered_skills = []
    
    for skill_entry in required_skills:
        skill_name = skill_entry['skill']
        if not coverage.get(skill_name, False):
            missing_skills.append({
                'skill': skill_name,
                'importance': skill_entry['importance'],
                'category': skill_entry['category'],
                'priority': _compute_priority(skill_entry['importance'])
            })
        else:
            covered_skills.append(skill_name)
    
    # Sort missing skills by importance (highest first)
    missing_skills.sort(key=lambda x: x['importance'], reverse=True)
    
    return {
        'covered': covered_skills,
        'missing': missing_skills,
        'required_skills': required_skills
    }


# ─── RULE-BASED INFERENCE ─────────────────────────────────────────────────────

# Inference Rules for Priority Scoring
PRIORITY_RULES = [
    {"condition": lambda imp: imp == 5, "priority": "Critical",  "color": "#ef4444"},
    {"condition": lambda imp: imp == 4, "priority": "High",      "color": "#f97316"},
    {"condition": lambda imp: imp == 3, "priority": "Medium",    "color": "#eab308"},
    {"condition": lambda imp: imp <= 2, "priority": "Low",       "color": "#22c55e"},
]


def _compute_priority(importance: int) -> str:
    """Apply inference rules to determine skill priority."""
    for rule in PRIORITY_RULES:
        if rule["condition"](importance):
            return rule["priority"]
    return "Medium"


def _compute_readiness_percentage(
    covered_skills: List[str],
    required_skills: List[Dict],
    student_skills: List[str]
) -> float:
    """
    Bayesian-weighted readiness calculation:
    Readiness = Σ(importance × covered) / Σ(importance × required)
    """
    if not required_skills:
        return 0.0
    
    total_weight = sum(s['importance'] for s in required_skills)
    coverage = forward_chain_coverage(student_skills, required_skills)
    covered_weight = sum(
        s['importance'] for s in required_skills if coverage.get(s['skill'], False)
    )
    
    if total_weight == 0:
        return 0.0
    return round((covered_weight / total_weight) * 100, 1)


# ─── MAIN ANALYZER FUNCTION ───────────────────────────────────────────────────

def analyze_skill_gap(
    student_skills: List[str],
    target_career: str
) -> Dict[str, Any]:
    """
    Main skill gap analysis entry point.
    Uses both Forward and Backward Chaining to produce comprehensive analysis.
    """
    # Backward chain to find prerequisites
    chain_result = backward_chain_prerequisites(target_career, student_skills)
    
    if "error" in chain_result:
        return chain_result
    
    required_skills = chain_result['required_skills']
    missing_skills = chain_result['missing']
    covered_skills = chain_result['covered']
    
    # Compute readiness
    readiness_pct = _compute_readiness_percentage(covered_skills, required_skills, student_skills)
    
    # Apply inference rules for overall assessment
    # RULE: IF readiness >= 80 THEN status = "Job Ready"
    # RULE: IF 60 <= readiness < 80 THEN status = "Almost Ready"
    # RULE: IF 40 <= readiness < 60 THEN status = "Developing"
    # RULE: IF readiness < 40 THEN status = "Beginner"
    if readiness_pct >= 80:
        status = "Job Ready"
        status_color = "#22c55e"
    elif readiness_pct >= 60:
        status = "Almost Ready"
        status_color = "#84cc16"
    elif readiness_pct >= 40:
        status = "Developing"
        status_color = "#eab308"
    else:
        status = "Beginner"
        status_color = "#ef4444"
    
    # Group missing skills by category
    missing_by_category = {}
    for ms in missing_skills:
        cat = ms['category']
        if cat not in missing_by_category:
            missing_by_category[cat] = []
        missing_by_category[cat].append(ms)
    
    return {
        "target_career": target_career,
        "readiness_percentage": readiness_pct,
        "status": status,
        "status_color": status_color,
        "total_required": len(required_skills),
        "skills_covered": len(covered_skills),
        "skills_missing": len(missing_skills),
        "covered_skills": covered_skills,
        "missing_skills": missing_skills,
        "missing_by_category": missing_by_category,
        "learning_priority": [ms['skill'] for ms in missing_skills if ms['priority'] in ['Critical', 'High']][:5]
    }


def get_available_careers() -> List[str]:
    """Return list of all supported careers."""
    return list(_CAREER_SKILLS_KB.keys())
