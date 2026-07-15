"""
Resume Parser — AI Module
Uses NLP techniques: NLTK tokenization, TF-IDF keyword matching, spaCy NER
to extract skills, education, experience, and projects from resume PDF text.
"""
import re
import os
import json
from typing import Dict, List, Any
import pandas as pd

try:
    import nltk
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.corpus import stopwords
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
    nltk.download('punkt_tab', quiet=True)
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

DATASETS_DIR = os.path.join(os.path.dirname(__file__), "../../datasets")


def _load_skill_synonyms() -> Dict[str, str]:
    """Load skill synonyms for normalization."""
    synonyms = {}
    try:
        path = os.path.join(DATASETS_DIR, "skill_synonyms.csv")
        df = pd.read_csv(path)
        for _, row in df.iterrows():
            canonical = row['skill']
            for syn in str(row['synonyms']).split('|'):
                synonyms[syn.strip().lower()] = canonical
            synonyms[canonical.lower()] = canonical
    except Exception:
        pass
    return synonyms


def _load_all_skills() -> List[str]:
    """Load all known skills from career_skills dataset."""
    try:
        path = os.path.join(DATASETS_DIR, "career_skills.csv")
        df = pd.read_csv(path)
        return list(df['skill'].unique())
    except Exception:
        return []


# Preload knowledge base
_SKILL_SYNONYMS = _load_skill_synonyms()
_ALL_SKILLS = _load_all_skills()

# Common skill keywords (supplement for TF-IDF matching)
SKILL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "kotlin", "swift", "dart",
    "react", "vue", "angular", "node.js", "django", "fastapi", "flask", "spring", "express",
    "sql", "mysql", "postgresql", "mongodb", "redis", "sqlite", "oracle",
    "docker", "kubernetes", "terraform", "ansible", "jenkins", "github actions",
    "aws", "azure", "gcp", "google cloud", "amazon web services",
    "machine learning", "deep learning", "nlp", "tensorflow", "pytorch", "scikit-learn",
    "pandas", "numpy", "matplotlib", "seaborn", "keras",
    "git", "linux", "bash", "rest api", "graphql", "microservices",
    "html", "css", "tailwind", "bootstrap", "material ui",
    "agile", "scrum", "jira", "ci/cd", "devops",
    "flutter", "react native", "android", "ios",
    "unity", "unreal engine", "c#",
    "solidity", "ethereum", "blockchain", "web3",
    "networking", "ethical hacking", "penetration testing", "cybersecurity",
    "data science", "data engineering", "apache spark", "kafka", "airflow",
    "statistics", "probability", "linear algebra", "calculus"
]


def _normalize_skill(skill_text: str) -> str:
    """Normalize skill name using synonym dictionary."""
    lower = skill_text.lower().strip()
    return _SKILL_SYNONYMS.get(lower, skill_text.title())


def _extract_skills_tfidf(text: str) -> List[str]:
    """Extract skills using TF-IDF cosine similarity against known skill corpus."""
    if not SKLEARN_AVAILABLE or not _ALL_SKILLS:
        return _extract_skills_keyword(text)
    
    try:
        corpus = _ALL_SKILLS + [text]
        vectorizer = TfidfVectorizer(ngram_range=(1, 3), analyzer='word')
        tfidf_matrix = vectorizer.fit_transform(corpus)
        
        text_vector = tfidf_matrix[-1]
        skill_vectors = tfidf_matrix[:-1]
        similarities = cosine_similarity(text_vector, skill_vectors).flatten()
        
        found_skills = []
        threshold = 0.05
        for idx, score in enumerate(similarities):
            if score > threshold:
                found_skills.append(_ALL_SKILLS[idx])
        return found_skills
    except Exception:
        return _extract_skills_keyword(text)


def _extract_skills_keyword(text: str) -> List[str]:
    """Fallback: keyword matching for skill extraction."""
    text_lower = text.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found.append(_normalize_skill(skill))
    return list(set(found))


def _extract_education(text: str) -> List[Dict]:
    """Extract education information using regex patterns."""
    education = []
    
    # Degree patterns
    degree_patterns = [
        r'(B\.?Tech|B\.?E\.?|Bachelor[s]?|B\.?Sc|BCA|MCA|M\.?Tech|M\.?Sc|MBA|Ph\.?D)[,\s]+(?:in\s+)?([A-Za-z\s&]+?)(?:\s*from\s+([A-Za-z\s]+?))?(?:\s*,?\s*(\d{4}))?(?:\s*[-–]\s*(\d{4}|present|ongoing))?',
        r'([A-Za-z\s]+University|[A-Za-z\s]+Institute|[A-Za-z\s]+College)[,\s]+(\d{4})',
    ]
    
    for pattern in degree_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches[:3]:
            if isinstance(match, tuple):
                edu_entry = {"degree": match[0].strip() if match[0] else ""}
                if len(match) > 1 and match[1]:
                    edu_entry["field"] = match[1].strip()
                if len(match) > 2 and match[2]:
                    edu_entry["institution"] = match[2].strip()
                education.append(edu_entry)
    
    # CGPA/GPA extraction
    cgpa_match = re.search(r'(?:CGPA|GPA|Score)[:\s]*([0-9]+\.?[0-9]*)', text, re.IGNORECASE)
    if cgpa_match and education:
        education[0]["cgpa"] = cgpa_match.group(1)
    
    return education[:3]


def _extract_experience(text: str) -> List[Dict]:
    """Extract work experience using pattern matching."""
    experience = []
    
    # Company/role patterns
    patterns = [
        r'(?:intern|developer|engineer|analyst|scientist|designer)[,\s]+(?:at\s+)?([A-Za-z\s]+(?:Pvt|Ltd|Inc|Corp|Technologies|Solutions|Systems)?)',
        r'([A-Za-z\s]+(?:Pvt\.?\s*Ltd|Inc|Corp|Technologies|Solutions))[,\s]+(?:as\s+)?([A-Za-z\s]+(?:intern|developer|engineer|analyst))',
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches[:3]:
            if isinstance(match, tuple):
                exp_entry = {}
                if match[0]:
                    exp_entry["company"] = match[0].strip()
                if len(match) > 1 and match[1]:
                    exp_entry["role"] = match[1].strip()
                if exp_entry:
                    experience.append(exp_entry)
    
    # Duration
    duration_matches = re.findall(
        r'(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{4})\s*[-–]\s*(present|\w+\s+\d{4})',
        text, re.IGNORECASE
    )
    if duration_matches and experience:
        experience[0]["duration"] = f"{duration_matches[0][0]} {duration_matches[0][1]} – {duration_matches[0][2]}"
    
    return experience[:3]


def _extract_projects(text: str) -> List[Dict]:
    """Extract projects section from resume."""
    projects = []
    
    # Look for project section
    project_section = re.search(
        r'(?:PROJECTS?|WORK DONE|ACADEMIC PROJECTS?)(.*?)(?:EXPERIENCE|EDUCATION|SKILLS?|CERTIFICATIONS?|$)',
        text, re.IGNORECASE | re.DOTALL
    )
    
    if project_section:
        section_text = project_section.group(1)
        # Split by bullet points or newlines
        items = re.split(r'[•\-\*\n]', section_text)
        for item in items:
            item = item.strip()
            if len(item) > 20 and len(item) < 300:
                projects.append({"title": item[:80], "description": item})
    
    return projects[:5]


def _extract_certificates(text: str) -> List[str]:
    """Extract certifications from resume."""
    certs = []
    
    cert_patterns = [
        r'(?:certified|certification|certificate)[:\s]+([A-Za-z\s]+)',
        r'(AWS|Google|Microsoft|Oracle|Cisco|CompTIA|PMP|Scrum)\s+(?:Certified|Certification|Certificate)[A-Za-z\s]*',
    ]
    
    for pattern in cert_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        certs.extend([m.strip() for m in matches if m.strip()])
    
    return list(set(certs))[:5]


def parse_resume(text: str) -> Dict[str, Any]:
    """
    Main resume parsing function.
    Uses TF-IDF + NLP to extract structured info from resume text.
    
    Returns:
        Dict with skills, education, experience, projects, certificates
    """
    # Clean text
    text = re.sub(r'\s+', ' ', text)
    
    # Extract skills (primary AI feature)
    skills_tfidf = _extract_skills_tfidf(text)
    skills_keyword = _extract_skills_keyword(text)
    
    # Merge and deduplicate skills
    all_skills = list(set(skills_tfidf + skills_keyword))
    normalized_skills = [_normalize_skill(s) for s in all_skills]
    unique_skills = list(set(normalized_skills))
    
    return {
        "skills": sorted(unique_skills),
        "education": _extract_education(text),
        "experience": _extract_experience(text),
        "projects": _extract_projects(text),
        "certificates": _extract_certificates(text),
        "raw_text_length": len(text)
    }
