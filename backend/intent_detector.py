"""
NLP-based intent detection for CareerIQ.
Uses keyword patterns + entity extraction to classify user messages.
"""

import re

# Intent definitions with trigger patterns
INTENT_PATTERNS = {
    "RESUME_UPLOAD": {
        "keywords": ["upload resume", "upload my resume", "parse resume", "here's my resume",
                      "attached resume", "resume file", "upload cv", "my cv", "share resume",
                      "analyze resume", "check my resume", "scan resume", "review my resume"],
        "weight": 1.0
    },
    "RESUME_FEEDBACK": {
        "keywords": ["resume feedback", "improve resume", "resume score", "ats score",
                      "rate my resume", "resume tips", "resume suggestions", "how is my resume",
                      "resume review", "optimize resume", "resume strength", "resume weak",
                      "resume good enough", "fix my resume", "resume analysis"],
        "weight": 1.0
    },

    "INTERVIEW_PREP": {
        "keywords": ["interview prep", "interview question", "prepare interview", "mock interview",
                      "practice interview", "interview tips", "behavioral question", "technical question",
                      "interview ready", "interview help", "common questions", "star method",
                      "prepare me for interview", "interview practice"],
        "weight": 1.0
    },
    "CAREER_ADVICE": {
        "keywords": ["career advice", "career path", "career roadmap", "career plan",
                      "career guidance", "skill gap", "upskill", "learn what", "what should i learn",
                      "career transition", "switch career", "grow career", "next step career",
                      "career development", "career goal", "career progression",
                      "course recommendation", "certification", "which course"],
        "weight": 1.0
    },
    "SALARY_INSIGHTS": {
        "keywords": ["salary", "pay range", "compensation", "how much earn", "salary range",
                      "salary benchmark", "pay scale", "salary data", "average salary",
                      "salary for", "expected salary", "salary trend", "earning potential",
                      "salary negotiation"],
        "weight": 1.0
    },

    "COVER_LETTER": {
        "keywords": ["cover letter", "write cover letter", "generate cover letter",
                      "cover letter help", "draft cover letter", "cover letter for"],
        "weight": 1.0
    },
    "LINKEDIN_OPTIMIZE": {
        "keywords": ["linkedin", "linkedin profile", "optimize linkedin", "linkedin summary",
                      "linkedin headline", "improve linkedin", "linkedin tips"],
        "weight": 1.0
    },
    "JOB_RECOMMEND": {
        "keywords": ["recommend jobs", "suggest jobs", "find jobs", "job matches", "job recommendations",
                      "matching jobs", "relevant jobs", "suggest a job", "find a job", "careers", "vacancies",
                      "open roles", "suitable roles", "get jobs", "show me jobs", "job openings"],
        "weight": 1.0
    },
}

GREETING_PATTERNS = [
    r"\b(hi|hello|hey|howdy|greetings|good morning|good afternoon|good evening|sup|yo)\b",
    r"\b(what's up|whats up|how are you|how do you do)\b",
]

THANKS_PATTERNS = [
    r"\b(thanks|thank you|thx|ty|appreciate|grateful)\b",
]


def detect_intent(message: str) -> dict:
    """
    Detect the intent of a user message.
    Returns: { intent: str, confidence: float, entities: dict }
    """
    msg_lower = message.lower().strip()

    # Check for greetings
    for pattern in GREETING_PATTERNS:
        if re.search(pattern, msg_lower):
            return {"intent": "GREETING", "confidence": 0.95, "entities": {}}

    # Check for thanks
    for pattern in THANKS_PATTERNS:
        if re.search(pattern, msg_lower):
            return {"intent": "THANKS", "confidence": 0.95, "entities": {}}

    # Score each intent based on keyword matches
    scores = {}
    for intent, config in INTENT_PATTERNS.items():
        score = 0
        matched_keywords = []
        for keyword in config["keywords"]:
            if keyword in msg_lower:
                score += len(keyword.split()) * config["weight"]
                matched_keywords.append(keyword)
        if score > 0:
            scores[intent] = {"score": score, "matched": matched_keywords}

    if scores:
        best_intent = max(scores, key=lambda k: scores[k]["score"])
        max_score = scores[best_intent]["score"]
        confidence = min(max_score / 5.0, 1.0)
        entities = extract_entities(msg_lower)
        return {
            "intent": best_intent,
            "confidence": confidence,
            "entities": entities,
            "matched_keywords": scores[best_intent]["matched"],
        }



    return {"intent": "SMALL_TALK", "confidence": 0.3, "entities": extract_entities(msg_lower)}


def extract_entities(text: str) -> dict:
    """Extract roles, skills, locations, and other entities from text."""
    entities = {"roles": [], "skills": [], "locations": [], "experience": None}

    # Comprehensive mapping of role keywords/abbreviations to standardized role titles
    role_mappings = {
        "data science": "data scientist",
        "data scientist": "data scientist",
        "machine learning": "machine learning engineer",
        "ml engineer": "machine learning engineer",
        "ml": "machine learning engineer",
        "software engineer": "software engineer",
        "software developer": "software engineer",
        "swe": "software engineer",
        "frontend developer": "frontend developer",
        "frontend engineer": "frontend developer",
        "frontend": "frontend developer",
        "backend developer": "backend developer",
        "backend engineer": "backend developer",
        "backend": "backend developer",
        "full stack developer": "full stack developer",
        "full stack": "full stack developer",
        "fullstack developer": "full stack developer",
        "fullstack": "full stack developer",
        "devops engineer": "devops engineer",
        "devops": "devops engineer",
        "product manager": "product manager",
        "pm": "product manager",
        "ux designer": "ux designer",
        "ui designer": "ui designer",
        "designer": "ux designer",
        "data analyst": "data analyst",
        "data engineer": "data engineer",
        "cybersecurity analyst": "cybersecurity analyst",
        "ios developer": "ios developer",
        "android developer": "android developer",
        "qa engineer": "qa engineer",
        "marketing manager": "marketing manager",
        "technical writer": "technical writer",
        "blockchain developer": "blockchain developer",
        "game developer": "game developer",
        "solutions architect": "solutions architect",
        "site reliability engineer": "site reliability engineer",
        "nlp engineer": "nlp engineer",
        "ai researcher": "ai researcher",
        "business analyst": "business analyst",
        "platform engineer": "platform engineer",
        "staff engineer": "staff engineer",
        "web developer": "web developer",
        "react developer": "react developer",
        "python developer": "python developer",
        "java developer": "java developer",
        "node.js developer": "node.js developer",
    }

    # Extract roles using regex word boundary matching sorted by length (longest matching first)
    for term, standard_role in sorted(role_mappings.items(), key=lambda x: len(x[0]), reverse=True):
        pattern = rf"\b{re.escape(term)}\b"
        if re.search(pattern, text):
            if standard_role not in entities["roles"]:
                entities["roles"].append(standard_role)

    # Common locations
    locations = [
        "san francisco", "new york", "seattle", "austin", "boston", "los angeles",
        "chicago", "denver", "remote", "bangalore", "london", "berlin", "toronto",
        "menlo park", "cupertino", "redmond", "sunnyvale", "san jose",
    ]
    for loc in locations:
        if loc in text:
            entities["locations"].append(loc.title())

    # Experience patterns
    exp_match = re.search(r"(\d+)\s*(?:years?|yrs?|yr)\s*(?:of\s*)?(?:experience|exp)?", text)
    if exp_match:
        entities["experience"] = int(exp_match.group(1))

    return entities
