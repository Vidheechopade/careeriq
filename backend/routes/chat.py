"""
Main chat endpoint for CareerIQ.
Routes messages through intent detection to appropriate engines.
"""

from flask import Blueprint, request, jsonify
from models import db, User, Skill, Resume
from intent_detector import detect_intent
from job_matcher import get_job_recommendations
from interview_engine import get_interview_questions
from career_advisor import get_career_roadmap
from salary_engine import get_salary_insights
from cover_letter import generate_cover_letter
from linkedin_optimizer import optimize_linkedin
from ats_engine import score_resume_for_feedback, compute_ats_score
from resume_parser import parse_resume_text
from rag_engine import get_rag_job_recommendations

chat_bp = Blueprint("chat", __name__)


@chat_bp.route("/api/chat", methods=["POST"])
def chat():
    """Main chat endpoint. Detects intent and routes to appropriate handler."""
    data = request.get_json()
    if not data or not data.get("message"):
        return jsonify({"error": "message is required"}), 400

    message = data["message"]
    user_id = data.get("user_id")

    # Get or create user
    user = None
    user_skills = []
    if user_id:
        user = User.query.get(user_id)
        if user:
            user_skills = [s.skill_name for s in user.skills]

    # Detect intent
    intent_result = detect_intent(message)
    intent = intent_result["intent"]
    entities = intent_result.get("entities", {})

    # If a role is found in the message, dynamically update target_role in the database
    if entities.get("roles") and user:
        user.target_role = entities["roles"][0]
        db.session.commit()

    # Route to handler
    if intent == "GREETING":
        response = handle_greeting(user)
    elif intent == "THANKS":
        response = handle_thanks(user)
    elif intent == "RESUME_UPLOAD":
        response = handle_resume_upload_prompt(user)
    elif intent == "RESUME_FEEDBACK":
        response = handle_resume_feedback(user, user_skills)
    elif intent == "INTERVIEW_PREP":
        response = handle_interview_prep(user, entities)
    elif intent == "CAREER_ADVICE":
        response = handle_career_advice(user, user_skills)
    elif intent == "SALARY_INSIGHTS":
        response = handle_salary_insights(user, entities)
    elif intent == "COVER_LETTER":
        response = handle_cover_letter(user, user_skills)
    elif intent == "LINKEDIN_OPTIMIZE":
        response = handle_linkedin(user, user_skills)
    elif intent == "JOB_RECOMMEND":
        response = handle_job_recommendation(user, user_skills)
    else:
        # Check if SMALL_TALK unrecognized input actually contains a target role
        if entities.get("roles"):
            role_display = entities["roles"][0].title()
            response = {
                "type": "role_switch",
                "message": f"Got it! Let's focus on **{role_display}** roles. 🎯\n\nWhat would you like to do?\n• 📊 **Salary info** — \"What is the salary?\"\n• 🎯 **Interview prep** — \"Prepare me for interviews\"\n• 🗺️ **Career advice** — \"Give me career advice\"",
            }
        else:
            response = handle_small_talk(message, user)

    response["intent"] = intent
    response["confidence"] = intent_result.get("confidence", 0)

    return jsonify(response), 200


def handle_greeting(user):
    if user and user.name:
        msg = f"Hey {user.name}! 👋 Welcome back to CareerIQ! How can I help you today?"
        if user.target_role:
            msg += f"\n\nI remember you're targeting **{user.target_role}** roles. Want to check new job matches or practice for interviews?"
    else:
        msg = "Hey there! 👋 I'm **CareerIQ**, your AI career assistant!\n\nI can help you with:\n📄 **Resume Analysis** — ATS scoring & feedback\n🎯 **Interview Prep** — Practice with real questions\n📊 **Salary Insights** — Know your worth\n🗺️ **Career Roadmap** — Plan your next move\n\nLet's get started! What's your name?"
    return {"type": "greeting", "message": msg}


def handle_thanks(user):
    name = user.name if user else ""
    return {
        "type": "thanks",
        "message": f"You're welcome{', ' + name if name else ''}! 😊 Anything else I can help with?\n\n💡 **Quick actions:** Resume Review | Interview Prep | Salary Check",
    }





def handle_resume_upload_prompt(user):
    return {
        "type": "resume_upload",
        "message": "📄 Great! I'm ready to analyze your resume.\n\nYou can:\n1. **Upload a PDF** using the attachment button below\n2. **Paste your resume text** directly in the chat\n\nI'll extract your skills, experience, and give you an ATS score!",
        "ui_component": "upload_prompt",
    }


def handle_resume_feedback(user, user_skills):
    if not user:
        return {
            "type": "resume_feedback",
            "message": "I don't have your resume yet! Please upload it first so I can analyze it. 📄",
            "ui_component": "upload_prompt",
        }

    latest_resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.version.desc()).first()
    if not latest_resume:
        return {
            "type": "resume_feedback",
            "message": "I don't have your resume on file yet. Upload it and I'll give you detailed ATS feedback! 📄",
            "ui_component": "upload_prompt",
        }

    feedback = score_resume_for_feedback(
        resume_skills=user_skills,
        resume_text=latest_resume.raw_text or "",
        resume_education=latest_resume.parsed_json.get("education", []) if latest_resume.parsed_json else [],
        resume_years=user.experience_years or 0,
    )

    score = feedback.get("ats_score", 0)
    skills_count = feedback.get("skills_count", 0)
    
    if latest_resume.parsed_json and latest_resume.parsed_json.get("markdown_response"):
        msg = latest_resume.parsed_json["markdown_response"]
    else:
        msg = f"📊 **Awesome, I've analyzed your resume!**\n\n"
        msg += f"You scored a **{score}/100** for ATS compatibility. "
        
        if score >= 80:
            msg += "Your resume looks fantastic and is very well-structured! 🌟 "
        elif score >= 60:
            msg += "Your resume is solid, but there's some room for optimization. "
        else:
            msg += "Your resume needs some tweaks to consistently pass ATS systems. "
            
        if skills_count < 5:
            msg += f"I noticed you only have {skills_count} skills detected. Adding more relevant keywords is the best way to boost your score!"
        else:
            msg += f"Great job highlighting {skills_count} skills!"
            
        msg += "\n\nCheck out your detailed breakdown and suggestions below 👇"
    
    return {
        "type": "resume_feedback",
        "message": msg,
        "ui_component": "ats_score",
        "data": feedback,
    }


def handle_interview_prep(user, entities):
    role = ""
    if entities.get("roles"):
        role = entities["roles"][0]
    elif user and user.target_role:
        role = user.target_role

    if not role:
        return {
            "type": "interview_prep",
            "message": "Which role would you like to prepare for? 🎯\n\n(e.g., *\"Software Engineer\"*, *\"Data Scientist\"*, *\"Product Manager\"*)",
        }

    questions = get_interview_questions(role=role, count=5)
    msg = f"🎯 **Interview Prep: {role.title()}**\n\nHere are 5 practice questions. Try answering them and I'll give feedback!"

    return {
        "type": "interview_prep",
        "message": msg,
        "ui_component": "interview_questions",
        "data": {"role": role, "questions": questions},
    }


def handle_career_advice(user, user_skills):
    target_role = ""
    if user and user.target_role:
        target_role = user.target_role

    if not target_role:
        return {
            "type": "career_advice",
            "message": "I'd love to give you career advice and a roadmap! 🗺️\n\nWhat is your target role? (e.g., *\"Data Scientist\"*, *\"Full Stack Developer\"*)",
        }

    experience = user.experience_years if user else 0

    roadmap = get_career_roadmap(
        current_skills=user_skills,
        target_role=target_role,
        experience_years=experience,
    )

    msg = f"🗺️ **Career Roadmap: {target_role.title()}**\n\nHere's your personalized path:"
    return {
        "type": "career_advice",
        "message": msg,
        "ui_component": "career_roadmap",
        "data": roadmap,
    }


def handle_job_recommendation(user, user_skills):
    if not user:
        return {
            "type": "job_recommendation",
            "message": "I don't have your profile setup yet! Please tell me your name first. 😊",
        }
        
    if not user.target_role and not user_skills:
        return {
            "type": "job_recommendation",
            "message": "To recommend matching jobs, I need to know your target role or see your skills.\n\nTell me: *\"I'm looking for React Developer roles\"* or upload your resume! 📄",
        }

    recommendations = get_rag_job_recommendations(user.id, limit=3)
    
    return {
        "type": "job_recommendation",
        "message": recommendations.get("message", "Here are the top matches I found for your profile:"),
        "ui_component": "job_cards",
        "data": recommendations.get("jobs", [])
    }


def handle_salary_insights(user, entities):
    role = ""
    if entities.get("roles"):
        role = entities["roles"][0]
    elif user and user.target_role:
        role = user.target_role

    if not role:
        return {
            "type": "salary_insights",
            "message": "💰 What role would you like salary insights for?\n\n(e.g., *\"Data Scientist\"*, *\"Machine Learning Engineer\"*)",
        }

    location = entities.get("locations", [None])[0] if entities.get("locations") else (user.location if user else None)
    experience = entities.get("experience") or (user.experience_years if user else 0)

    insights = get_salary_insights(role=role, location=location, experience_years=experience or 0)

    if not insights.get("found"):
        return {"type": "salary_insights", "message": insights["message"]}

    msg = f"💰 **Salary Insights: {insights['role']}**"
    return {
        "type": "salary_insights",
        "message": msg,
        "ui_component": "salary_chart",
        "data": insights,
    }





def handle_cover_letter(user, user_skills):
    if not user:
        return {
            "type": "cover_letter",
            "message": "I need your profile to generate a cover letter. What's your name?",
        }

    job_title = user.target_role
    if not job_title:
        return {
            "type": "cover_letter",
            "message": "✉️ To write a tailored cover letter, I need to know your target role.\n\nWhat role are you targeting? (e.g., *\"Data Scientist\"*)",
        }

    result = generate_cover_letter(
        user_name=user.name or "Candidate",
        user_skills=user_skills,
        user_experience=user.experience_years or 0,
        job_title=job_title,
        company="[Company Name]",
        job_skills=[],
    )

    msg = "✉️ **Cover Letter Generated!**\n\nHere's a draft tailored to your profile:"
    return {
        "type": "cover_letter",
        "message": msg,
        "ui_component": "cover_letter",
        "data": result,
    }


def handle_linkedin(user, user_skills):
    if not user:
        return {
            "type": "linkedin",
            "message": "I need your profile to optimize LinkedIn. What's your name?",
        }

    target_role = user.target_role
    if not target_role:
        return {
            "type": "linkedin",
            "message": "💼 To optimize your LinkedIn profile, let me know what role you are targeting.\n\nWhat is your target role? (e.g., *\"Data Scientist\"*)",
        }

    result = optimize_linkedin(
        user_name=user.name or "",
        current_skills=user_skills,
        target_role=target_role,
        experience_years=user.experience_years or 0,
    )

    msg = "💼 **LinkedIn Profile Optimization**\n\nHere are your optimized suggestions:"
    return {
        "type": "linkedin",
        "message": msg,
        "ui_component": "linkedin_tips",
        "data": result,
    }


def handle_small_talk(message, user):
    msg_lower = message.lower()

    if any(w in msg_lower for w in ["help", "what can you do", "features", "capabilities"]):
        return {
            "type": "help",
            "message": "I'm **CareerIQ**, your AI career assistant! Here's what I can do:\n\n📄 **Resume Analysis** — \"Upload resume\" or \"Review my resume\"\n🎯 **Interview Prep** — \"Prepare me for an interview\"\n📊 **Salary Insights** — \"What's the salary for data scientists?\"\n🗺️ **Career Roadmap** — \"Give me career advice\"\n✉️ **Cover Letter** — \"Write me a cover letter\"\n💼 **LinkedIn** — \"Optimize my LinkedIn\"\n\nJust type naturally — I'll understand! 😊",
        }

    # Check if user is setting up profile (e.g., "My name is John")
    if any(w in msg_lower for w in ["my name is", "i am", "i'm", "call me"]):
        import re
        name_match = re.search(r"(?:my name is|i am|i'm|call me)\s+([A-Za-z\s]+)", msg_lower)
        if name_match and user:
            new_name = name_match.group(1).strip().title()
            user.name = new_name
            db.session.commit()
            return {
                "type": "profile_update",
                "message": f"Nice to meet you, **{new_name}**! 🎉\n\nTo personalize your experience, tell me:\n1. What role are you targeting? (e.g., Software Engineer)\n2. How many years of experience do you have?\n3. Your preferred location?\n\nOr just say something like: *\"I'm targeting data scientist roles with 3 years experience in San Francisco\"*",
            }

    return {
        "type": "small_talk",
        "message": "I'm here to help with your career journey! 😊\n\nTry asking me about:\n• **Resume help** — \"Review my resume\"\n• **Interview prep** — \"Prepare me for interviews\"\n• **Salary info** — \"Salary for product managers\"\n\n💡 **Tip:** Upload your resume to unlock personalized recommendations!",
    }
