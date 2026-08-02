"""
Job matching and recommendation engine for CareerIQ.
Multi-factor scoring: skill_match(40%) + location_match(20%) + salary_fit(20%) + experience_fit(20%)
"""

from models import Job, db
from ats_engine import compute_ats_score


def search_jobs(query: str = None, skills: list = None, location: str = None,
                experience: int = None, limit: int = 5) -> list:
    """Search and rank jobs based on filters and skill matching."""
    jobs = Job.query.all()

    if not jobs:
        return []

    scored_jobs = []
    for job in jobs:
        score_data = score_job_match(
            job=job,
            user_skills=skills or [],
            user_location=location,
            user_experience=experience,
            query=query,
        )
        scored_jobs.append({
            "job": job.to_dict(),
            "match_score": score_data["total_score"],
            "breakdown": score_data,
        })

    # Sort by match score descending
    scored_jobs.sort(key=lambda x: x["match_score"], reverse=True)

    # Filter by query if provided
    if query:
        query_lower = query.lower()
        scored_jobs = [
            j for j in scored_jobs
            if query_lower in j["job"]["title"].lower()
            or query_lower in j["job"]["company"].lower()
            or any(query_lower in s.lower() for s in (j["job"]["required_skills"] or []))
        ] or scored_jobs  # Fallback to all if no query matches

    return scored_jobs[:limit]


def score_job_match(job: Job, user_skills: list, user_location: str = None,
                     user_experience: int = None, query: str = None) -> dict:
    """
    Multi-factor scoring for a single job.
    Score = skill_match(40%) + location_match(20%) + salary_fit(20%) + experience_fit(20%)
    """
    job_dict = job if isinstance(job, dict) else job.to_dict()

    # --- Skill Match (40%) ---
    job_skills = job_dict.get("required_skills", [])
    user_skills_lower = set(s.lower() for s in user_skills)
    job_skills_lower = set(s.lower() for s in job_skills)

    if job_skills_lower:
        matched = user_skills_lower & job_skills_lower
        skill_score = (len(matched) / len(job_skills_lower)) * 100
    else:
        skill_score = 50

    # --- Location Match (20%) ---
    location_score = 50  # Default
    if user_location and job_dict.get("location"):
        job_loc = job_dict["location"].lower()
        user_loc = user_location.lower()
        if user_loc in job_loc or job_loc in user_loc:
            location_score = 100
        elif "remote" in job_loc:
            location_score = 90
        elif job_loc.split(",")[0].strip() == user_loc.split(",")[0].strip():
            location_score = 80

    # --- Experience Fit (20%) ---
    exp_min = job_dict.get("experience_min", 0)
    if user_experience is not None:
        if user_experience >= exp_min:
            exp_score = 100
        elif user_experience >= exp_min - 1:
            exp_score = 80
        else:
            exp_score = max(20, (user_experience / max(exp_min, 1)) * 100)
    else:
        exp_score = 50

    # --- Total Score ---
    total = round(
        (skill_score * 0.40) + (location_score * 0.20) +
        (50 * 0.20) + (exp_score * 0.20), 1  # salary_fit defaults to 50
    )

    # --- Why This Job ---
    reasons = []
    matched_skills = user_skills_lower & job_skills_lower if job_skills_lower else set()
    if len(matched_skills) > 0:
        top = list(matched_skills)[:3]
        reasons.append(f"Your skills in {', '.join(top)} match this role perfectly.")
    if location_score >= 90:
        reasons.append(f"Location match: {job_dict.get('location', 'N/A')}.")
    if exp_score == 100:
        reasons.append("Your experience level is a great fit.")
    if not reasons:
        reasons.append(f"Explore this {job_dict.get('title', 'role')} opportunity at {job_dict.get('company', 'this company')}.")

    return {
        "total_score": total,
        "skill_score": round(skill_score, 1),
        "location_score": round(location_score, 1),
        "experience_score": round(exp_score, 1),
        "matched_skills": sorted(list(matched_skills)) if job_skills_lower else [],
        "missing_skills": sorted(list(job_skills_lower - user_skills_lower)) if job_skills_lower else [],
        "why_this_job": " ".join(reasons[:2]),
    }


def get_job_recommendations(user_skills: list, user_location: str = None,
                             user_experience: int = None, limit: int = 5) -> list:
    """Get top job recommendations for a user based on their profile."""
    return search_jobs(
        skills=user_skills,
        location=user_location,
        experience=user_experience,
        limit=limit,
    )
