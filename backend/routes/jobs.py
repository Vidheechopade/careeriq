"""
Job search and recommendation routes for CareerIQ.
"""

from flask import Blueprint, request, jsonify
from models import db, Job, Skill
from job_matcher import search_jobs, get_job_recommendations

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.route("/api/jobs/search", methods=["GET"])
def search():
    """Search jobs with optional filters."""
    query = request.args.get("q", "")
    location = request.args.get("location", "")
    experience = request.args.get("experience", type=int)
    skills = request.args.getlist("skills")
    limit = request.args.get("limit", 5, type=int)

    results = search_jobs(
        query=query or None,
        skills=skills,
        location=location or None,
        experience=experience,
        limit=limit,
    )
    return jsonify({"jobs": results, "total": len(results)}), 200


@jobs_bp.route("/api/jobs/recommend/<int:user_id>", methods=["GET"])
def recommend(user_id):
    """Get personalized job recommendations for a user."""
    from models import User
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    user_skills = [s.skill_name for s in user.skills]
    results = get_job_recommendations(
        user_skills=user_skills,
        user_location=user.location,
        user_experience=int(user.experience_years or 0),
        limit=5,
    )
    return jsonify({"jobs": results, "total": len(results)}), 200


@jobs_bp.route("/api/jobs", methods=["GET"])
def list_all():
    """List all available jobs."""
    jobs = Job.query.all()
    return jsonify({"jobs": [j.to_dict() for j in jobs], "total": len(jobs)}), 200
