"""
Application tracker routes for CareerIQ.
"""

from flask import Blueprint, request, jsonify
from application_tracker import add_application, update_application_status, get_user_applications, delete_application

applications_bp = Blueprint("applications", __name__)


@applications_bp.route("/api/applications", methods=["POST"])
def create():
    """Track a new job application."""
    data = request.get_json()
    if not data or not data.get("user_id") or not data.get("job_id"):
        return jsonify({"error": "user_id and job_id are required"}), 400

    result = add_application(
        user_id=data["user_id"],
        job_id=data["job_id"],
        notes=data.get("notes", ""),
    )
    status = 200 if result.get("success") else 400
    return jsonify(result), status


@applications_bp.route("/api/applications/<int:user_id>", methods=["GET"])
def get_all(user_id):
    """Get all applications for a user."""
    result = get_user_applications(user_id)
    return jsonify(result), 200


@applications_bp.route("/api/applications/<int:app_id>", methods=["PATCH"])
def update(app_id):
    """Update an application's status."""
    data = request.get_json()
    if not data or not data.get("status"):
        return jsonify({"error": "status is required"}), 400

    result = update_application_status(app_id, data["status"])
    status = 200 if result.get("success") else 400
    return jsonify(result), status


@applications_bp.route("/api/applications/<int:app_id>", methods=["DELETE"])
def remove(app_id):
    """Remove an application from tracking."""
    result = delete_application(app_id)
    status = 200 if result.get("success") else 404
    return jsonify(result), status
