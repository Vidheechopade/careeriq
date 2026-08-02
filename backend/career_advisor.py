"""
Career advisor for CareerIQ.
Generates personalized roadmaps, skill gap analysis, and course recommendations.
"""

import os
import json
from groq import Groq

# Default fallback data if API fails
DEFAULT_ROLE_DATA = {
    "software engineer": {
        "core_skills": ["python", "java", "data structures", "algorithms", "system design", "git", "sql", "rest api"],
        "nice_to_have": ["docker", "kubernetes", "aws", "ci/cd", "microservices", "agile"],
        "certifications": ["AWS Certified Developer", "Google Cloud Professional"],
        "courses": [
            {"name": "CS50: Introduction to Computer Science", "platform": "edX", "level": "beginner"},
            {"name": "System Design Interview", "platform": "Educative", "level": "intermediate"}
        ],
    }
}

GROQ_ADVISOR_PROMPT = """You are an expert AI Career Coach. 
Generate a personalized career roadmap for a user transitioning into a specific target role.
Analyze their current skills and experience level, and provide a structured JSON response.

You MUST return ONLY a valid JSON object matching this exact structure (no markdown wrapper):
{
  "target_role": "Target Role",
  "career_stage": "Fresher | Mid-Level | Senior",
  "stage_advice": "1-2 sentences of specific advice for their career stage.",
  "readiness_pct": 50, // integer between 0 and 100
  "timeline": "3-6 months",
  "core_skills_have": ["skill1", "skill2"],
  "core_skills_missing": ["skill3", "skill4"],
  "bonus_skills_have": [],
  "bonus_skills_missing": ["skill5"],
  "recommended_courses": [
    {"name": "Course Name", "platform": "Platform Name", "level": "beginner/intermediate/advanced"}
  ],
  "certifications": ["Cert 1", "Cert 2"],
  "milestones": [
    {
      "step": 1,
      "title": "Milestone Title",
      "description": "Actionable description",
      "duration": "2 weeks",
      "status": "pending"
    }
  ]
}
"""

def get_career_roadmap(current_skills: list, target_role: str, experience_years: float = 0) -> dict:
    """Generate a personalized career roadmap using Groq LLM."""
    
    # Try Groq API first
    groq_api_key = os.environ.get("GROQ_API_KEY")
    if groq_api_key:
        try:
            client = Groq(api_key=groq_api_key)
            prompt = f"User has {experience_years} years of experience.\nCurrent Skills: {', '.join(current_skills)}.\nTarget Role: {target_role}."
            
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": GROQ_ADVISOR_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            content = completion.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            print(f"Groq Advisor API error: {e}")
            # Fall through to default logic

    # --- FALLBACK LOGIC ---
    role_lower = target_role.lower().strip()
    role_data = DEFAULT_ROLE_DATA.get("software engineer")

    current_lower = set(s.lower() for s in current_skills)
    core_required = set(role_data["core_skills"])
    nice_to_have = set(role_data["nice_to_have"])

    core_have = current_lower & core_required
    core_missing = core_required - current_lower
    bonus_have = current_lower & nice_to_have
    bonus_missing = nice_to_have - current_lower

    readiness = round((len(core_have) / max(len(core_required), 1)) * 100, 0)

    if experience_years <= 1:
        stage = "Fresher"
        stage_advice = "Focus on building a strong foundation through projects and open-source contributions."
        timeline = "3-6 months"
    else:
        stage = "Experienced"
        stage_advice = "Focus on leadership, system design, and deepening expertise."
        timeline = "1-3 months"

    milestones = [
        {
            "step": 1,
            "title": "Fill Core Skill Gaps",
            "description": f"Learn: {', '.join(list(core_missing)[:4])}",
            "duration": "4-6 weeks",
            "status": "pending",
        },
        {
            "step": 2,
            "title": "Build Portfolio Projects",
            "description": "Create 2-3 projects showcasing your skills.",
            "duration": "3-4 weeks",
            "status": "pending",
        }
    ]

    return {
        "target_role": target_role,
        "career_stage": stage,
        "stage_advice": stage_advice,
        "readiness_pct": readiness,
        "timeline": timeline,
        "core_skills_have": sorted(list(core_have)),
        "core_skills_missing": sorted(list(core_missing)),
        "bonus_skills_have": sorted(list(bonus_have)),
        "bonus_skills_missing": sorted(list(bonus_missing)),
        "recommended_courses": role_data["courses"],
        "certifications": role_data["certifications"],
        "milestones": milestones,
    }
