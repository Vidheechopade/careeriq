"""
SQLAlchemy models for CareerIQ database.
Tables: users, resumes, skills, jobs, applications, interview_sessions
"""

from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=True)
    target_role = db.Column(db.String(200), nullable=True)
    experience_years = db.Column(db.Float, default=0)
    location = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    resumes = db.relationship("Resume", backref="user", lazy=True, cascade="all, delete-orphan")
    skills = db.relationship("Skill", backref="user", lazy=True, cascade="all, delete-orphan")
    applications = db.relationship("Application", backref="user", lazy=True, cascade="all, delete-orphan")
    interview_sessions = db.relationship("InterviewSession", backref="user", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "target_role": self.target_role,
            "experience_years": self.experience_years,
            "location": self.location,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    raw_text = db.Column(db.Text, nullable=True)
    parsed_json = db.Column(db.JSON, nullable=True)
    ats_score = db.Column(db.Float, nullable=True)
    uploaded_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    version = db.Column(db.Integer, default=1)
    filename = db.Column(db.String(300), nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "parsed_json": self.parsed_json,
            "ats_score": self.ats_score,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
            "version": self.version,
            "filename": self.filename,
        }


class Skill(db.Model):
    __tablename__ = "skills"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    skill_name = db.Column(db.String(100), nullable=False)
    proficiency = db.Column(db.String(50), default="intermediate")  # beginner, intermediate, advanced, expert
    source = db.Column(db.String(50), default="resume")  # resume, manual, inferred

    def to_dict(self):
        return {
            "id": self.id,
            "skill_name": self.skill_name,
            "proficiency": self.proficiency,
            "source": self.source,
        }


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    company = db.Column(db.String(200), nullable=False)
    location = db.Column(db.String(200), nullable=True)
    salary_min = db.Column(db.Integer, nullable=True)
    salary_max = db.Column(db.Integer, nullable=True)
    required_skills = db.Column(db.JSON, nullable=True)  # list of skill strings
    experience_min = db.Column(db.Integer, default=0)
    posted_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    description = db.Column(db.Text, nullable=True)
    job_type = db.Column(db.String(50), default="full-time")  # full-time, part-time, contract, remote

    applications = db.relationship("Application", backref="job", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "salary_min": self.salary_min,
            "salary_max": self.salary_max,
            "required_skills": self.required_skills or [],
            "experience_min": self.experience_min,
            "posted_at": self.posted_at.isoformat() if self.posted_at else None,
            "description": self.description,
            "job_type": self.job_type,
        }


class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)
    status = db.Column(db.String(50), default="applied")  # applied, interview, offer, rejected
    applied_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    notes = db.Column(db.Text, nullable=True)

    def to_dict(self):
        job = Job.query.get(self.job_id)
        return {
            "id": self.id,
            "user_id": self.user_id,
            "job_id": self.job_id,
            "status": self.status,
            "applied_at": self.applied_at.isoformat() if self.applied_at else None,
            "notes": self.notes,
            "job": job.to_dict() if job else None,
        }


class InterviewSession(db.Model):
    __tablename__ = "interview_sessions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    role = db.Column(db.String(200), nullable=False)
    questions_json = db.Column(db.JSON, nullable=True)
    score = db.Column(db.Float, nullable=True)
    practiced_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "role": self.role,
            "questions_json": self.questions_json,
            "score": self.score,
            "practiced_at": self.practiced_at.isoformat() if self.practiced_at else None,
        }
