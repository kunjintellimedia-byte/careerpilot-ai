"""
Recommendation Engine — AI Module
Content-based filtering + Rule-based recommendation system.
Recommends: Courses, Projects, Certificates, YouTube resources
based on student's skill gaps and career goals.
"""
import os
from typing import Dict, List, Any
import pandas as pd

DATASETS_DIR = os.path.join(os.path.dirname(__file__), "../../datasets")


def _load_datasets() -> Dict[str, pd.DataFrame]:
    """Load recommendation datasets."""
    dfs = {}
    for name in ["courses", "projects", "certificates"]:
        try:
            path = os.path.join(DATASETS_DIR, f"{name}.csv")
            dfs[name] = pd.read_csv(path)
        except Exception as e:
            print(f"Warning: Could not load {name}.csv: {e}")
            dfs[name] = pd.DataFrame()
    return dfs


_DATASETS = _load_datasets()

# YouTube playlist recommendations per skill
YOUTUBE_PLAYLISTS = {
    "Python": {"title": "Python Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=rfscVS0vtbw", "duration": "4h"},
    "JavaScript": {"title": "JavaScript Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=PkZNo7MFNFg", "duration": "3h30m"},
    "React": {"title": "React Full Course 2024", "channel": "Dave Gray", "url": "https://www.youtube.com/watch?v=RVFAyFWO4go", "duration": "8h"},
    "Machine Learning": {"title": "Machine Learning Full Course", "channel": "Simplilearn", "url": "https://www.youtube.com/watch?v=GwIo3gDZCVQ", "duration": "9h"},
    "Docker": {"title": "Docker Full Course", "channel": "TechWorld with Nana", "url": "https://www.youtube.com/watch?v=3c-iBn73dDE", "duration": "3h55m"},
    "Kubernetes": {"title": "Kubernetes Tutorial", "channel": "TechWorld with Nana", "url": "https://www.youtube.com/watch?v=X48VuDVv0do", "duration": "4h"},
    "AWS": {"title": "AWS Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=ulprqHHWlng", "duration": "5h25m"},
    "SQL": {"title": "SQL Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=HXV3zeQKqGY", "duration": "4h20m"},
    "Git": {"title": "Git and GitHub Tutorial", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=RGOj5yH7evk", "duration": "1h8m"},
    "Node.js": {"title": "Node.js Full Course", "channel": "Dave Gray", "url": "https://www.youtube.com/watch?v=f2EqECiTBL8", "duration": "8h"},
    "TypeScript": {"title": "TypeScript Full Course", "channel": "Traversy Media", "url": "https://www.youtube.com/watch?v=BCg4U1FzODs", "duration": "1h30m"},
    "Linux": {"title": "Linux Command Line Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=sWbUDq4S6Y8", "duration": "4h"},
    "Flutter": {"title": "Flutter Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=VPvVD8t02U8", "duration": "3h20m"},
    "Deep Learning": {"title": "Deep Learning Crash Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=VyWAvY2CF9c", "duration": "2h25m"},
    "NLP": {"title": "NLP with Python Tutorial", "channel": "sentdex", "url": "https://www.youtube.com/watch?v=FLZvOKSCkxY", "duration": "3h"},
    "Django": {"title": "Django Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=F5mRW0jo-U4", "duration": "3h45m"},
    "FastAPI": {"title": "FastAPI Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=0sOvCWFmrtA", "duration": "19h"},
    "Kubernetes": {"title": "Kubernetes Tutorial for Beginners", "channel": "TechWorld with Nana", "url": "https://www.youtube.com/watch?v=X48VuDVv0do", "duration": "4h"},
    "TensorFlow": {"title": "TensorFlow 2.0 Complete Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=tPYj3fFJGjk", "duration": "6h45m"},
    "Pandas": {"title": "Pandas Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/watch?v=vmEHCJofslg", "duration": "4h"},
    "CSS": {"title": "CSS Full Course", "channel": "Dave Gray", "url": "https://www.youtube.com/watch?v=n4R2E7O-Ngo", "duration": "11h"},
}

# Websites for learning
LEARNING_WEBSITES = [
    {"name": "LeetCode", "url": "https://leetcode.com", "focus": "DSA & Coding Interview", "free": True},
    {"name": "HackerRank", "url": "https://hackerrank.com", "focus": "Programming Challenges", "free": True},
    {"name": "Kaggle", "url": "https://kaggle.com", "focus": "Data Science & ML", "free": True},
    {"name": "freeCodeCamp", "url": "https://freecodecamp.org", "focus": "Web Development", "free": True},
    {"name": "The Odin Project", "url": "https://theodinproject.com", "focus": "Full Stack Web Dev", "free": True},
    {"name": "roadmap.sh", "url": "https://roadmap.sh", "focus": "Career Roadmaps", "free": True},
    {"name": "CS50 Harvard", "url": "https://cs50.harvard.edu", "focus": "Computer Science", "free": True},
    {"name": "DevDocs", "url": "https://devdocs.io", "focus": "API Documentation", "free": True},
    {"name": "MDN Web Docs", "url": "https://developer.mozilla.org", "focus": "Web Standards", "free": True},
    {"name": "Exercism", "url": "https://exercism.org", "focus": "Programming Practice", "free": True},
]


def _content_based_filter(
    missing_skills: List[str],
    dataset: pd.DataFrame,
    skill_column: str,
    n: int = 3
) -> List[Dict]:
    """
    Content-based filtering: match items to missing skills.
    Score = overlap between item's skill tags and student's missing skills.
    """
    if dataset.empty or not missing_skills:
        return []
    
    missing_lower = {s.lower() for s in missing_skills}
    results = []
    
    for _, row in dataset.iterrows():
        item_skill = str(row.get(skill_column, "")).lower()
        
        # Content-based score: does this item address a missing skill?
        score = 0.0
        for missing in missing_lower:
            if missing in item_skill or item_skill in missing:
                score += 1.0
            elif any(word in item_skill for word in missing.split()):
                score += 0.5
        
        if score > 0:
            item_dict = row.to_dict()
            item_dict["relevance_score"] = round(score, 2)
            results.append(item_dict)
    
    # Sort by relevance
    results.sort(key=lambda x: x["relevance_score"], reverse=True)
    return results[:n]


def get_recommendations(
    skills: List[str],
    missing_skills: List[str],
    target_career: str,
    n_each: int = 5
) -> Dict[str, Any]:
    """
    Generate comprehensive recommendations using:
    1. Content-based filtering for courses/certs
    2. Rule-based matching for projects
    3. Curated YouTube playlists
    4. Learning websites
    """
    datasets = _DATASETS
    
    # 1. Course Recommendations (content-based)
    course_recs = _content_based_filter(
        missing_skills, datasets.get("courses", pd.DataFrame()), "skill", n=n_each
    )
    
    # 2. Project Recommendations (career + skill based)
    project_recs = []
    if not datasets.get("projects", pd.DataFrame()).empty:
        projects_df = datasets["projects"]
        career_projects = projects_df[
            projects_df["career"].str.lower().str.contains(target_career.lower(), na=False)
        ].head(3)
        skill_projects = _content_based_filter(
            missing_skills, projects_df, "tech_stack", n=n_each
        )
        all_projects = career_projects.to_dict("records") + skill_projects
        # Deduplicate by title
        seen = set()
        for p in all_projects:
            if p["title"] not in seen:
                seen.add(p["title"])
                project_recs.append(p)
                if len(project_recs) >= n_each:
                    break
    
    # 3. Certificate Recommendations (content-based)
    cert_recs = _content_based_filter(
        missing_skills, datasets.get("certificates", pd.DataFrame()), "skill", n=n_each
    )
    
    # 4. YouTube Playlists (rule-based: IF missing_skill THEN recommend_playlist)
    youtube_recs = []
    for skill in missing_skills:
        for playlist_skill, playlist_info in YOUTUBE_PLAYLISTS.items():
            if skill.lower() in playlist_skill.lower() or playlist_skill.lower() in skill.lower():
                youtube_recs.append({**playlist_info, "for_skill": skill})
                break
        if len(youtube_recs) >= n_each:
            break
    
    # 5. Learning websites (static curated list)
    websites = LEARNING_WEBSITES[:5]
    
    return {
        "courses": course_recs,
        "projects": project_recs,
        "certificates": cert_recs,
        "youtube_playlists": youtube_recs,
        "learning_websites": websites,
        "missing_skills_addressed": missing_skills[:n_each]
    }
