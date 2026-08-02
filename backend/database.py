"""
Database initialization and seed data loading for CareerIQ.
"""

import json
import os
from datetime import datetime, timezone
from models import db, Job


def init_db(app):
    """Initialize database and create tables."""
    with app.app_context():
        db.create_all()
        if Job.query.count() == 0:
            seed_jobs(app)


def seed_jobs(app):
    """Load seed job data from JSON file."""
    seed_path = os.path.join(os.path.dirname(__file__), "seed_data", "jobs.json")
    if not os.path.exists(seed_path):
        return

    with open(seed_path, "r") as f:
        jobs_data = json.load(f)

    with app.app_context():
        for jd in jobs_data:
            job = Job(
                title=jd["title"],
                company=jd["company"],
                location=jd.get("location", "Remote"),
                salary_min=jd.get("salary_min"),
                salary_max=jd.get("salary_max"),
                required_skills=jd.get("required_skills", []),
                experience_min=jd.get("experience_min", 0),
                description=jd.get("description", ""),
                job_type=jd.get("job_type", "full-time"),
                posted_at=datetime.now(timezone.utc),
            )
            db.session.add(job)
        db.session.commit()
        print(f"✅ Seeded {len(jobs_data)} jobs into the database.")
