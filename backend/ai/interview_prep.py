"""
Interview Prep — AI Module
Knowledge base Q&A generator with rule-based difficulty selection
and NLP-based question variation.
"""
import os
import random
from typing import Dict, List, Any, Optional
import pandas as pd

DATASETS_DIR = os.path.join(os.path.dirname(__file__), "../../datasets")


def _load_questions_kb() -> pd.DataFrame:
    """Load interview questions knowledge base."""
    try:
        path = os.path.join(DATASETS_DIR, "interview_questions.csv")
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()


_QUESTIONS_KB = _load_questions_kb()

# NLP Question Variation Templates
QUESTION_PREFIXES = [
    "Can you explain",
    "How would you describe",
    "Walk me through",
    "Tell me about",
    "What is your understanding of",
    "How do you approach",
    "Give me an example of",
]

# Coding questions by difficulty
CODING_QUESTIONS = {
    "Easy": [
        {"question": "Write a function to reverse a string in Python.", "answer": "def reverse_string(s): return s[::-1]", "type": "Coding", "difficulty": "Easy"},
        {"question": "Find the maximum element in a list without using max().", "answer": "Iterate through list, maintain a running max variable, compare each element.", "type": "Coding", "difficulty": "Easy"},
        {"question": "Check if a number is prime.", "answer": "Check divisibility from 2 to sqrt(n). If no divisor found, it's prime.", "type": "Coding", "difficulty": "Easy"},
        {"question": "Count occurrences of each character in a string.", "answer": "Use a dictionary or collections.Counter({'a': 2, 'b': 1})", "type": "Coding", "difficulty": "Easy"},
        {"question": "Implement a stack using a list in Python.", "answer": "Use list.append() for push and list.pop() for pop operations.", "type": "Coding", "difficulty": "Easy"},
    ],
    "Medium": [
        {"question": "Implement binary search on a sorted array.", "answer": "Use low/high pointers, calculate mid = (low+high)//2, compare target with mid, adjust pointers.", "type": "Coding", "difficulty": "Medium"},
        {"question": "Find all pairs in an array that sum to a target value.", "answer": "Use a hash set: for each num, check if (target - num) is in the set.", "type": "Coding", "difficulty": "Medium"},
        {"question": "Implement a queue using two stacks.", "answer": "Use two stacks: push to stack1, pop from stack2 (move from stack1 if empty).", "type": "Coding", "difficulty": "Medium"},
        {"question": "Find the longest common prefix among a list of strings.", "answer": "Sort strings, compare first and last string character by character.", "type": "Coding", "difficulty": "Medium"},
        {"question": "Detect a cycle in a linked list.", "answer": "Use Floyd's cycle detection (slow/fast pointers). If they meet, cycle exists.", "type": "Coding", "difficulty": "Medium"},
    ],
    "Hard": [
        {"question": "Implement LRU (Least Recently Used) Cache.", "answer": "Use OrderedDict (Python) or doubly linked list + hashmap for O(1) get and put operations.", "type": "Coding", "difficulty": "Hard"},
        {"question": "Find the median of two sorted arrays.", "answer": "Use binary search to partition arrays. O(log(min(m,n))) time complexity.", "type": "Coding", "difficulty": "Hard"},
        {"question": "Serialize and deserialize a binary tree.", "answer": "Use BFS/DFS to convert tree to string representation and back. Handle null nodes.", "type": "Coding", "difficulty": "Hard"},
        {"question": "Find the minimum window substring.", "answer": "Sliding window technique with character frequency maps and two pointers.", "type": "Coding", "difficulty": "Hard"},
    ]
}

# Fallback questions if dataset is empty
FALLBACK_QUESTIONS = {
    "Technical": [
        {"career": "General", "question": "Explain the concept of Object-Oriented Programming.", "answer": "OOP is a paradigm based on objects containing data and methods. Key principles: Encapsulation, Inheritance, Polymorphism, Abstraction.", "type": "Technical", "difficulty": "Easy"},
        {"career": "General", "question": "What is time complexity and why does it matter?", "answer": "Time complexity measures algorithm efficiency as input size grows. Big O notation (O(1), O(log n), O(n), O(n²)) helps compare algorithms.", "type": "Technical", "difficulty": "Medium"},
        {"career": "General", "question": "What is the difference between stack and heap memory?", "answer": "Stack: LIFO, automatic allocation for local variables, faster. Heap: dynamic allocation, manual management, slower, for objects.", "type": "Technical", "difficulty": "Medium"},
    ],
    "HR": [
        {"career": "General", "question": "Tell me about yourself.", "answer": "Concise professional summary: background, relevant skills, key achievements, why you're interested in this role.", "type": "HR", "difficulty": "Easy"},
        {"career": "General", "question": "Why do you want to work here?", "answer": "Research the company, align their mission with your goals, mention specific projects/products you admire.", "type": "HR", "difficulty": "Easy"},
        {"career": "General", "question": "Describe a challenging project and how you handled it.", "answer": "Use STAR method: Situation, Task, Action, Result. Focus on your specific contribution and outcome.", "type": "HR", "difficulty": "Medium"},
        {"career": "General", "question": "Where do you see yourself in 5 years?", "answer": "Show ambition aligned with role growth: technical expertise → team leadership → impactful projects.", "type": "HR", "difficulty": "Easy"},
    ]
}


def get_interview_questions(
    career: str,
    question_type: Optional[str] = None,
    difficulty: Optional[str] = None,
    count: int = 10
) -> Dict[str, Any]:
    """
    Generate interview questions for a given career.
    Uses rule-based selection from knowledge base + coding questions.
    """
    questions = []
    
    # 1. Load from dataset KB
    if not _QUESTIONS_KB.empty:
        filtered = _QUESTIONS_KB.copy()
        
        # Rule: Filter by career
        career_filtered = filtered[
            filtered['career'].str.lower().str.contains(career.lower(), na=False)
        ]
        if career_filtered.empty:
            career_filtered = filtered  # Fallback to all
        
        # Rule: Filter by type
        if question_type and question_type != "All":
            type_filtered = career_filtered[
                career_filtered['type'].str.lower() == question_type.lower()
            ]
            if not type_filtered.empty:
                career_filtered = type_filtered
        
        # Rule: Filter by difficulty
        if difficulty and difficulty != "All":
            diff_filtered = career_filtered[
                career_filtered['difficulty'].str.lower() == difficulty.lower()
            ]
            if not diff_filtered.empty:
                career_filtered = diff_filtered
        
        # Convert to list of dicts
        kb_questions = career_filtered.to_dict("records")
        random.shuffle(kb_questions)
        questions.extend(kb_questions[:count])
    
    # 2. Add coding questions if needed
    if not question_type or question_type in ["Coding", "All"]:
        diff = difficulty if difficulty in ["Easy", "Medium", "Hard"] else "Medium"
        coding_q = CODING_QUESTIONS.get(diff, CODING_QUESTIONS["Medium"])
        questions.extend(random.sample(coding_q, min(2, len(coding_q))))
    
    # 3. Fallback if still empty
    if not questions:
        for q_type, q_list in FALLBACK_QUESTIONS.items():
            questions.extend(q_list[:2])
    
    # Deduplicate and limit
    seen = set()
    unique_questions = []
    for q in questions:
        q_text = q.get("question", "")
        if q_text not in seen:
            seen.add(q_text)
            unique_questions.append({
                "id": len(unique_questions) + 1,
                "question": q_text,
                "answer": q.get("answer", ""),
                "type": q.get("type", "Technical"),
                "difficulty": q.get("difficulty", "Medium"),
                "career": q.get("career", career),
            })
    
    random.shuffle(unique_questions)
    final_questions = unique_questions[:count]
    
    # Stats
    types_count = {}
    diff_count = {}
    for q in final_questions:
        types_count[q["type"]] = types_count.get(q["type"], 0) + 1
        diff_count[q["difficulty"]] = diff_count.get(q["difficulty"], 0) + 1
    
    return {
        "career": career,
        "total": len(final_questions),
        "questions": final_questions,
        "by_type": types_count,
        "by_difficulty": diff_count,
    }
