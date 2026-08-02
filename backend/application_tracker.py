"""
Application tracker for CareerIQ.
CRUD operations for tracking job applications.
"""

from datetime import datetime, timezone
from models import db, Application, Job


def add_application(user_id: int, job_id: int, notes: str = "") -> dict:
    """Add a new job application to tracking."""
    existing = Application.query.filter_by(user_id=user_id, job_id=job_id).first()
    if existing:
        return {"error": "You've already tracked this application.", "application": existing.to_dict()}

    app = Application(
        user_id=user_id,
        job_id=job_id,
        status="applied",
        notes=notes,
        applied_at=datetime.now(timezone.utc),
    )
    db.session.add(app)
    db.session.commit()
    return {"success": True, "application": app.to_dict()}


def update_application_status(app_id: int, status: str) -> dict:
    """Update application status."""
    valid_statuses = ["applied", "interview", "offer", "rejected"]
    if status.lower() not in valid_statuses:
        return {"error": f"Invalid status. Use one of: {', '.join(valid_statuses)}"}

    app = Application.query.get(app_id)
    if not app:
        return {"error": "Application not found."}

    app.status = status.lower()
    db.session.commit()
    return {"success": True, "application": app.to_dict()}


def get_user_applications(user_id: int) -> dict:
    """Get all applications for a user, organized by status for kanban view."""
    apps = Application.query.filter_by(user_id=user_id).all()
    kanban = {"applied": [], "interview": [], "offer": [], "rejected": []}

    for app in apps:
        app_dict = app.to_dict()
        status = app.status.lower()
        if status in kanban:
            kanban[status].append(app_dict)

    return {
        "total": len(apps),
        "kanban": kanban,
        "applications": [a.to_dict() for a in apps],
    }


def delete_application(app_id: int) -> dict:
    """Remove an application from tracking."""
    app = Application.query.get(app_id)
    if not app:
        return {"error": "Application not found."}
    db.session.delete(app)
    db.session.commit()
    return {"success": True}
