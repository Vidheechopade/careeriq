"""
User profile routes for CareerIQ.
"""

from flask import Blueprint, request, jsonify
from models import db, User, Skill

user_bp = Blueprint("user", __name__)


@user_bp.route("/api/user", methods=["POST"])
def create_or_update_user():
    """Create or update a user profile."""
    data = request.get_json()
    if not data or not data.get("name"):
        return jsonify({"error": "Name is required"}), 400

    email = data.get("email", "")
    user = None
    if email:
        user = User.query.filter_by(email=email).first()

    if not user and data.get("id"):
        user = User.query.get(data["id"])

    if user:
        user.name = data.get("name", user.name)
        user.target_role = data.get("target_role", user.target_role)
        user.experience_years = data.get("experience_years", user.experience_years)
        user.location = data.get("location", user.location)
        if email:
            user.email = email
    else:
        user = User(
            name=data["name"],
            email=email or None,
            target_role=data.get("target_role", ""),
            experience_years=data.get("experience_years", 0),
            location=data.get("location", ""),
        )
        db.session.add(user)

    db.session.commit()
    return jsonify({"user": user.to_dict()}), 200


@user_bp.route("/api/user/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """Get a user profile by ID."""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404

    skills = [s.to_dict() for s in user.skills]
    user_data = user.to_dict()
    user_data["skills"] = skills
    return jsonify({"user": user_data}), 200
