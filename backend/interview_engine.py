"""
Interview preparation engine for CareerIQ.
Generates role-specific questions across categories with model answers.
"""

import random
import json
from datetime import datetime, timezone
from models import db, InterviewSession

QUESTION_BANK = {
    "software engineer": {
        "technical": [
            {"q": "Explain the difference between a stack and a queue. When would you use each?", "a": "A stack follows LIFO (Last In, First Out) — use for undo operations, recursive calls. A queue follows FIFO (First In, First Out) — use for task scheduling, BFS traversal.", "difficulty": "easy"},
            {"q": "What is the time complexity of searching in a hash table? What about worst case?", "a": "Average case O(1), worst case O(n) when all keys hash to the same bucket. Good hash functions and resizing minimize collisions.", "difficulty": "easy"},
            {"q": "Describe the SOLID principles and give an example of the Single Responsibility Principle.", "a": "SOLID: Single Responsibility, Open/Closed, Liskov Substitution, Interface Segregation, Dependency Inversion. SRP: A class should have one reason to change — e.g., separate data validation from database persistence.", "difficulty": "medium"},
            {"q": "How would you design a URL shortener service?", "a": "Key components: Base62 encoding for short URLs, database to store mappings, 301 redirects, caching layer (Redis) for hot URLs, analytics tracking. Handle collision with retry or counter-based IDs.", "difficulty": "hard"},
            {"q": "Explain the difference between SQL and NoSQL databases. When would you choose each?", "a": "SQL: structured schemas, ACID compliance, joins — good for transactional data. NoSQL: flexible schemas, horizontal scaling — good for large-scale, semi-structured data like social media feeds.", "difficulty": "medium"},
        ],
        "behavioral": [
            {"q": "Tell me about a time you had to debug a critical production issue.", "a": "Use STAR: Situation (production outage), Task (identify root cause), Action (analyzed logs, found memory leak, deployed fix), Result (restored service in 30 min, added monitoring to prevent recurrence).", "difficulty": "medium"},
            {"q": "Describe a situation where you disagreed with a team member's technical approach.", "a": "STAR: Explain the disagreement professionally, how you presented data/evidence for your approach, the compromise reached, and positive outcome for the project.", "difficulty": "medium"},
            {"q": "Tell me about a project you're most proud of and why.", "a": "Choose a project with measurable impact. Highlight technical challenges overcome, your specific contributions, teamwork, and quantified results.", "difficulty": "easy"},
        ],
        "hr": [
            {"q": "Why do you want to work at our company?", "a": "Research the company's mission, recent achievements, tech stack, and culture. Connect your skills and career goals to their specific needs.", "difficulty": "easy"},
            {"q": "Where do you see yourself in 5 years?", "a": "Show ambition aligned with the company: growing technically (e.g., architect role), taking on leadership, contributing to impactful projects.", "difficulty": "easy"},
            {"q": "What is your greatest weakness?", "a": "Choose a genuine area for improvement, show self-awareness, and explain concrete steps you're taking to improve.", "difficulty": "easy"},
        ],
    },
    "data scientist": {
        "technical": [
            {"q": "Explain the bias-variance tradeoff.", "a": "Bias = error from wrong assumptions (underfitting). Variance = error from sensitivity to training data (overfitting). Goal: find the sweet spot that minimizes total error.", "difficulty": "medium"},
            {"q": "What is the difference between L1 and L2 regularization?", "a": "L1 (Lasso) adds absolute value penalty → feature selection (sparse weights). L2 (Ridge) adds squared penalty → smaller but non-zero weights. L1 good for feature selection, L2 for multicollinearity.", "difficulty": "medium"},
            {"q": "How would you handle an imbalanced dataset?", "a": "Techniques: SMOTE oversampling, undersampling majority class, class weights in model, ensemble methods, evaluation with F1/AUC-ROC instead of accuracy.", "difficulty": "medium"},
            {"q": "Explain how a random forest works and its advantages over a single decision tree.", "a": "Random forest = ensemble of decision trees trained on random subsets of data and features. Advantages: reduced overfitting, better generalization, feature importance rankings.", "difficulty": "easy"},
        ],
        "behavioral": [
            {"q": "Tell me about a time your analysis led to a significant business decision.", "a": "STAR format: describe the business question, your analytical approach, key insight discovered, and measurable business impact.", "difficulty": "medium"},
            {"q": "Describe a time when your model didn't perform as expected in production.", "a": "Discuss root cause (data drift, feature engineering gap), how you diagnosed it, fix applied, and monitoring added.", "difficulty": "medium"},
        ],
        "hr": [
            {"q": "How do you stay updated with the latest ML research?", "a": "Mention: arXiv papers, conferences (NeurIPS, ICML), Kaggle competitions, online courses, tech blogs, study groups.", "difficulty": "easy"},
        ],
    },
    "product manager": {
        "technical": [
            {"q": "How would you prioritize features for a new product launch?", "a": "Use frameworks like RICE (Reach, Impact, Confidence, Effort), MoSCoW, or value-vs-effort matrix. Consider user research data, business goals, and technical feasibility.", "difficulty": "medium"},
            {"q": "Describe how you would measure the success of a feature.", "a": "Define KPIs aligned with goals: adoption rate, retention impact, revenue lift, NPS change. Set up A/B test, track metrics over time, iterate based on data.", "difficulty": "medium"},
        ],
        "behavioral": [
            {"q": "Tell me about a time you had to make a decision with incomplete data.", "a": "STAR: Describe the ambiguity, how you gathered available signals, your decision framework, the outcome, and what you learned.", "difficulty": "medium"},
        ],
        "hr": [
            {"q": "What product do you admire and why?", "a": "Choose a product you genuinely use. Analyze its user experience, business model, competitive moat, and one improvement you'd suggest.", "difficulty": "easy"},
        ],
    },
    "default": {
        "technical": [
            {"q": "Walk me through a challenging technical problem you solved recently.", "a": "Use structured format: Problem → Analysis → Solution → Result. Quantify impact where possible.", "difficulty": "medium"},
        ],
        "behavioral": [
            {"q": "Tell me about a time you worked under pressure to meet a tight deadline.", "a": "STAR: Situation (tight deadline), Task (your responsibility), Action (prioritization, communication, execution), Result (delivered on time, lessons learned).", "difficulty": "medium"},
            {"q": "Describe a situation where you had to learn a new technology quickly.", "a": "Explain your learning approach, resources used, how you applied the knowledge, and the successful outcome.", "difficulty": "easy"},
        ],
        "hr": [
            {"q": "Tell me about yourself.", "a": "Structure: Current role + key achievements → relevant past experience → why this role excites you. Keep to 2 minutes.", "difficulty": "easy"},
            {"q": "What are your salary expectations?", "a": "Research market rates beforehand. Give a range based on your research, express flexibility, focus on the total compensation package.", "difficulty": "medium"},
        ],
    },
}


def get_interview_questions(role: str, category: str = None, count: int = 5) -> list:
    """Get interview questions for a specific role and category."""
    role_lower = role.lower().strip()

    # Find matching role in question bank
    questions_pool = QUESTION_BANK.get(role_lower, QUESTION_BANK["default"])

    if category and category in questions_pool:
        pool = questions_pool[category]
    else:
        pool = []
        for cat_questions in questions_pool.values():
            pool.extend(cat_questions)

    selected = random.sample(pool, min(count, len(pool)))

    return [{
        "question": q["q"],
        "model_answer": q["a"],
        "difficulty": q["difficulty"],
        "category": category or "mixed",
    } for q in selected]


def create_interview_session(user_id: int, role: str, questions: list) -> InterviewSession:
    """Create a new interview practice session."""
    session = InterviewSession(
        user_id=user_id,
        role=role,
        questions_json=questions,
        score=None,
        practiced_at=datetime.now(timezone.utc),
    )
    db.session.add(session)
    db.session.commit()
    return session


def evaluate_answer(question: str, user_answer: str, model_answer: str) -> dict:
    """Simple evaluation of user's answer against model answer."""
    if not user_answer.strip():
        return {"score": 0, "feedback": "No answer provided. Try to give a structured response."}

    # Simple heuristic scoring
    word_count = len(user_answer.split())
    model_keywords = set(model_answer.lower().split())
    answer_keywords = set(user_answer.lower().split())
    overlap = len(model_keywords & answer_keywords)
    keyword_score = min(100, (overlap / max(len(model_keywords), 1)) * 150)

    length_score = 100 if 30 <= word_count <= 200 else (70 if word_count >= 15 else 30)
    score = round((keyword_score * 0.6 + length_score * 0.4), 0)
    score = min(100, max(0, score))

    if score >= 80:
        feedback = "Excellent answer! You covered the key points well."
    elif score >= 60:
        feedback = "Good attempt! Consider adding more specific examples and details."
    elif score >= 40:
        feedback = "Fair response. Try using the STAR method for behavioral questions."
    else:
        feedback = "Needs improvement. Review the model answer and practice structuring your response."

    return {"score": score, "feedback": feedback, "word_count": word_count}
