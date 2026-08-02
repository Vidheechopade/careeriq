"""
Resume routes for CareerIQ.
"""

import os
from flask import Blueprint, request, jsonify, current_app
from models import db, User, Resume, Skill
from resume_parser import parse_resume_text, parse_resume_from_pdf
from ats_engine import score_resume_for_feedback

resume_bp = Blueprint("resume", __name__)


@resume_bp.route("/api/resume/upload", methods=["POST"])
def upload_resume():
    """Upload and parse a resume (file or text)."""
    user_id = request.form.get("user_id") or request.args.get("user_id")
    if not user_id:
        return jsonify({"error": "user_id is required"}), 400

    user = User.query.get(int(user_id))
    if not user:
        return jsonify({"error": "User not found"}), 404

    raw_text = ""
    filename = ""

    # Handle file upload
    if "file" in request.files:
        file = request.files["file"]
        if file.filename:
            filename = file.filename
            upload_dir = current_app.config.get("UPLOAD_FOLDER", "uploads")
            os.makedirs(upload_dir, exist_ok=True)
            filepath = os.path.join(upload_dir, f"user_{user_id}_{filename}")
            file.save(filepath)

            if filename.lower().endswith(".pdf"):
                raw_text = parse_resume_from_pdf(filepath)
            else:
                raw_text = open(filepath, "r", errors="ignore").read()
    elif request.is_json:
        data = request.get_json()
        raw_text = data.get("text", "")
        filename = data.get("filename", "pasted_text")
    elif request.form.get("text"):
        raw_text = request.form.get("text", "")
        filename = "pasted_text"

    if not raw_text.strip():
        return jsonify({"error": "Could not extract text from resume. Please try a different format."}), 400

    # Parse resume
    parsed = parse_resume_text(raw_text)

    # Get version number
    existing_count = Resume.query.filter_by(user_id=int(user_id)).count()

    # Save resume record
    resume = Resume(
        user_id=int(user_id),
        raw_text=raw_text,
        parsed_json=parsed,
        filename=filename,
        version=existing_count + 1,
    )
    db.session.add(resume)

    # Support both old and new parsed structure
    profile_data = parsed.get("profile_data", parsed)

    # Update user skills from resume
    for skill_name in profile_data.get("skills", []):
        existing_skill = Skill.query.filter_by(user_id=int(user_id), skill_name=skill_name).first()
        if not existing_skill:
            skill = Skill(user_id=int(user_id), skill_name=skill_name, source="resume")
            db.session.add(skill)

    # Update user info from resume if available
    if profile_data.get("name") and not user.name:
        user.name = profile_data["name"]
    
    # Handle experience years properly
    exp_years = profile_data.get("experience_years") or profile_data.get("total_years", 0)
    if exp_years and exp_years > 0 and not user.experience_years:
        user.experience_years = exp_years

    # Generate feedback score
    feedback = score_resume_for_feedback(
        resume_skills=profile_data.get("skills", []),
        resume_text=raw_text,
        resume_education=parsed.get("education", []),
        resume_years=exp_years,
    )
    resume.ats_score = feedback["ats_score"]

    db.session.commit()

    return jsonify({
        "resume": resume.to_dict(),
        "parsed": parsed,
        "feedback": feedback,
    }), 200


@resume_bp.route("/api/resume/<int:user_id>", methods=["GET"])
def get_resumes(user_id):
    """Get all resumes for a user."""
    resumes = Resume.query.filter_by(user_id=user_id).order_by(Resume.version.desc()).all()
    return jsonify({"resumes": [r.to_dict() for r in resumes]}), 200
