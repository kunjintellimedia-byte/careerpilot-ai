"""
Career Predictor — AI Module
Implements:
- Random Forest Classifier (primary model)
- Naive Bayes Classifier (ensemble member)
- Feature engineering from student profile
- Bayesian probability for confidence scores
Trained on synthetic dataset of 2000+ student profiles.
"""
import os
import json
import pickle
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional

try:
    from sklearn.ensemble import RandomForestClassifier, VotingClassifier
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.tree import DecisionTreeClassifier
    from sklearn.preprocessing import LabelEncoder, MultiLabelBinarizer
    from sklearn.model_selection import train_test_split
    from sklearn.pipeline import Pipeline
    from sklearn.metrics import accuracy_score
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

DATASETS_DIR = os.path.join(os.path.dirname(__file__), "../../datasets")
MODEL_CACHE_PATH = os.path.join(os.path.dirname(__file__), "_model_cache.pkl")

_MODEL_CACHE = {}


def _load_and_train_model():
    """Load dataset and train the career prediction ML model."""
    global _MODEL_CACHE
    
    if not SKLEARN_AVAILABLE:
        return None
    
    try:
        df = pd.read_csv(os.path.join(DATASETS_DIR, "student_profiles.csv"))
        
        # Get all unique skills
        all_skills = set()
        for skills_str in df['skills']:
            for skill in str(skills_str).split('|'):
                all_skills.add(skill.strip())
        all_skills = sorted(list(all_skills))
        
        # Feature Engineering
        # 1. Skill binary vector (one-hot)
        def skills_to_vector(skills_str: str, all_skills: List[str]) -> List[int]:
            skill_set = {s.strip() for s in str(skills_str).split('|')}
            return [1 if s in skill_set else 0 for s in all_skills]
        
        X_skills = np.array([skills_to_vector(s, all_skills) for s in df['skills']])
        
        # 2. Numerical features
        X_numerical = df[['cgpa', 'num_skills', 'projects', 'certificates', 'semester']].fillna(0).values
        
        # Combine features
        X = np.hstack([X_skills, X_numerical])
        
        # Target
        le = LabelEncoder()
        y = le.fit_transform(df['career'])
        
        # Train/test split
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Model 1: Random Forest
        rf_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        rf_model.fit(X_train, y_train)
        rf_acc = accuracy_score(y_test, rf_model.predict(X_test))
        
        # Model 2: Naive Bayes (on skill features only - needs non-negative)
        nb_model = MultinomialNB(alpha=1.0)
        nb_model.fit(X_train, y_train)
        nb_acc = accuracy_score(y_test, nb_model.predict(X_test))
        
        # Model 3: Decision Tree
        dt_model = DecisionTreeClassifier(max_depth=8, random_state=42)
        dt_model.fit(X_train, y_train)
        dt_acc = accuracy_score(y_test, dt_model.predict(X_test))
        
        _MODEL_CACHE = {
            'rf_model': rf_model,
            'nb_model': nb_model,
            'dt_model': dt_model,
            'label_encoder': le,
            'all_skills': all_skills,
            'rf_accuracy': rf_acc,
            'nb_accuracy': nb_acc,
            'dt_accuracy': dt_acc,
        }
        
        print(f"✅ Career Predictor trained: RF={rf_acc:.2f}, NB={nb_acc:.2f}, DT={dt_acc:.2f}")
        return _MODEL_CACHE
        
    except Exception as e:
        print(f"⚠️ Career Predictor training failed: {e}")
        return None


def _get_model():
    """Get cached model or train new one."""
    global _MODEL_CACHE
    if not _MODEL_CACHE:
        _load_and_train_model()
    return _MODEL_CACHE


def _skills_to_vector(skills: List[str], all_skills: List[str]) -> np.ndarray:
    """Convert skills list to binary feature vector."""
    skills_lower = {s.lower() for s in skills}
    vector = []
    for skill in all_skills:
        covered = skill.lower() in skills_lower or any(
            skill.lower() in s or s in skill.lower() for s in skills_lower
        )
        vector.append(1 if covered else 0)
    return np.array(vector)


# ─── BAYESIAN CONFIDENCE CALCULATION ─────────────────────────────────────────

def _bayesian_confidence(
    rf_proba: np.ndarray,
    nb_proba: np.ndarray,
    dt_proba: np.ndarray,
    weights: tuple = (0.5, 0.25, 0.25)
) -> np.ndarray:
    """
    Bayesian ensemble: combine model probabilities with weights.
    P(career | student) ∝ w1*P_RF + w2*P_NB + w3*P_DT
    """
    combined = weights[0] * rf_proba + weights[1] * nb_proba + weights[2] * dt_proba
    # Normalize to sum to 1
    total = combined.sum()
    if total > 0:
        combined = combined / total
    return combined


# ─── RULE-BASED CAREER MATCHING ───────────────────────────────────────────────

CAREER_RULES = {
    "AI/ML Engineer": {
        "required": ["Python", "Machine Learning", "Scikit-learn"],
        "bonus": ["TensorFlow", "PyTorch", "Deep Learning", "NLP"],
        "cgpa_min": 7.0
    },
    "Data Scientist": {
        "required": ["Python", "Statistics", "Pandas"],
        "bonus": ["Machine Learning", "R", "SQL", "Tableau"],
        "cgpa_min": 7.0
    },
    "Backend Developer": {
        "required": ["Python", "SQL", "REST API"],
        "bonus": ["Docker", "PostgreSQL", "Django", "FastAPI"],
        "cgpa_min": 6.0
    },
    "Frontend Developer": {
        "required": ["JavaScript", "HTML", "CSS"],
        "bonus": ["React", "TypeScript", "Vue.js"],
        "cgpa_min": 6.0
    },
    "Full Stack Developer": {
        "required": ["JavaScript", "React", "Node.js"],
        "bonus": ["SQL", "Docker", "MongoDB"],
        "cgpa_min": 6.5
    },
    "DevOps Engineer": {
        "required": ["Docker", "Linux", "CI/CD"],
        "bonus": ["Kubernetes", "Terraform", "AWS"],
        "cgpa_min": 6.0
    },
    "Cloud Engineer": {
        "required": ["AWS", "Linux", "Networking"],
        "bonus": ["Kubernetes", "Terraform", "GCP"],
        "cgpa_min": 6.5
    },
    "Cyber Security Engineer": {
        "required": ["Networking", "Linux", "Ethical Hacking"],
        "bonus": ["Cryptography", "Penetration Testing"],
        "cgpa_min": 6.5
    },
    "Mobile Developer": {
        "required": ["Flutter", "REST API", "Git"],
        "bonus": ["Firebase", "Kotlin", "React Native"],
        "cgpa_min": 6.0
    },
    "Game Developer": {
        "required": ["Unity", "C#", "Game Design"],
        "bonus": ["C++", "Unreal Engine"],
        "cgpa_min": 6.0
    },
    "Data Engineer": {
        "required": ["Python", "SQL", "ETL"],
        "bonus": ["Apache Spark", "Kafka", "Airflow", "AWS"],
        "cgpa_min": 7.0
    },
    "Blockchain Developer": {
        "required": ["Solidity", "Ethereum", "JavaScript"],
        "bonus": ["Web3.js", "Smart Contracts", "Cryptography"],
        "cgpa_min": 7.0
    }
}


def _rule_based_score(skills: List[str], cgpa: float, interests: List[str]) -> Dict[str, float]:
    """Rule-based career scoring as prior for Bayesian update."""
    skills_lower = {s.lower() for s in skills}
    scores = {}
    
    for career, rules in CAREER_RULES.items():
        score = 0.0
        
        # Check required skills
        required_met = sum(
            1 for r in rules["required"] if r.lower() in skills_lower
        )
        score += (required_met / max(len(rules["required"]), 1)) * 0.6
        
        # Check bonus skills
        bonus_met = sum(
            1 for b in rules["bonus"] if b.lower() in skills_lower
        )
        score += (bonus_met / max(len(rules["bonus"]), 1)) * 0.3
        
        # CGPA bonus
        if cgpa >= rules.get("cgpa_min", 6.0):
            score += 0.1
        
        # Interest alignment
        career_lower = career.lower()
        for interest in interests:
            if interest.lower() in career_lower or career_lower in interest.lower():
                score = min(1.0, score + 0.15)
        
        scores[career] = score
    
    return scores


# ─── MAIN PREDICTION FUNCTION ─────────────────────────────────────────────────

def predict_careers(
    skills: List[str],
    cgpa: float,
    interests: List[str] = [],
    projects_count: int = 0,
    certs_count: int = 0
) -> Dict[str, Any]:
    """
    Predict top career matches using ensemble ML + rule-based system.
    Returns top 5 predictions with confidence percentages.
    """
    model_cache = _get_model()
    rule_scores = _rule_based_score(skills, cgpa, interests)
    
    predictions = []
    
    if model_cache:
        all_skills_list = model_cache['all_skills']
        le = model_cache['label_encoder']
        rf_model = model_cache['rf_model']
        nb_model = model_cache['nb_model']
        dt_model = model_cache['dt_model']
        
        # Build feature vector
        skill_vector = _skills_to_vector(skills, all_skills_list)
        numerical = np.array([[cgpa, len(skills), projects_count, certs_count, 7]])
        X = np.hstack([skill_vector, numerical[0]]).reshape(1, -1)
        
        # Get probabilities from each model
        rf_proba = rf_model.predict_proba(X)[0]
        nb_proba = nb_model.predict_proba(X)[0]
        dt_proba = dt_model.predict_proba(X)[0]
        
        # Bayesian ensemble
        ensemble_proba = _bayesian_confidence(rf_proba, nb_proba, dt_proba)
        
        # Map class indices to career names
        career_names = le.classes_
        
        # Get top 12 predictions and merge with rule-based scores
        ml_scores = {career_names[i]: float(ensemble_proba[i]) for i in range(len(career_names))}
        
        # Hybrid score: 70% ML + 30% Rule-based
        for career in career_names:
            ml_score = ml_scores.get(career, 0.0)
            rule_score = rule_scores.get(career, 0.0)
            hybrid_score = 0.7 * ml_score + 0.3 * rule_score
            
            # Get match percentage for this career
            from ai.skill_gap_analyzer import analyze_skill_gap
            try:
                gap_result = analyze_skill_gap(skills, career)
                readiness = gap_result.get("readiness_percentage", 0) / 100
            except Exception:
                readiness = rule_score
            
            predictions.append({
                "career": career,
                "confidence": round(hybrid_score * 100, 1),
                "ml_score": round(ml_score * 100, 1),
                "rule_score": round(rule_score * 100, 1),
                "skill_match": round(readiness * 100, 1),
            })
    else:
        # Fallback: pure rule-based
        for career, score in rule_scores.items():
            predictions.append({
                "career": career,
                "confidence": round(score * 100, 1),
                "ml_score": 0.0,
                "rule_score": round(score * 100, 1),
                "skill_match": round(score * 80, 1),
            })
    
    # Sort by confidence and return top 5
    predictions.sort(key=lambda x: x["confidence"], reverse=True)
    top_predictions = predictions[:5]
    
    # Normalize confidence to make top career 85-95%
    if top_predictions:
        max_conf = top_predictions[0]["confidence"]
        if max_conf > 0:
            scale = min(95, max(60, max_conf)) / max_conf
            for p in top_predictions:
                p["confidence"] = round(min(97, p["confidence"] * scale), 1)
    
    return {
        "top_career": top_predictions[0]["career"] if top_predictions else "Unknown",
        "predictions": top_predictions,
        "model_accuracy": round(model_cache.get('rf_accuracy', 0) * 100, 1) if model_cache else 0,
        "method": "Random Forest + Naive Bayes Ensemble (Bayesian)" if model_cache else "Rule-Based Expert System"
    }


# Train model on startup
import threading
threading.Thread(target=_load_and_train_model, daemon=True).start()
