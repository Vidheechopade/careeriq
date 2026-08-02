"""
ATS scoring engine for CareerIQ.
Computes match scores between resumes and job descriptions using TF-IDF + cosine similarity.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compute_ats_score(resume_skills: list, job_skills: list,
                      resume_years: float, required_years: int,
                      resume_education: list = None) -> dict:
    """
    Compute a comprehensive ATS score.

    Score = skills(50%) + experience(30%) + education(20%)

    Returns:
        dict with score breakdown, matched/missing skills, and recommendation
    """
    # --- Skill Match (50% weight) ---
    resume_skills_lower = set(s.lower().strip() for s in resume_skills)
    job_skills_lower = set(s.lower().strip() for s in job_skills)

    matched_skills = resume_skills_lower & job_skills_lower
    missing_skills = job_skills_lower - resume_skills_lower
    extra_skills = resume_skills_lower - job_skills_lower

    if len(job_skills_lower) > 0:
        skill_score = (len(matched_skills) / len(job_skills_lower)) * 100
    else:
        skill_score = 100

    # Bonus for TF-IDF cosine similarity on the full skill text
    tfidf_bonus = 0
    if resume_skills and job_skills:
        try:
            vectorizer = TfidfVectorizer()
            resume_text = " ".join(resume_skills)
            job_text = " ".join(job_skills)
            tfidf_matrix = vectorizer.fit_transform([resume_text, job_text])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            tfidf_bonus = similarity * 10  # Up to 10 bonus points
        except Exception:
            tfidf_bonus = 0

    skill_score = min(100, skill_score + tfidf_bonus)

    # --- Experience Match (30% weight) ---
    if required_years <= 0:
        exp_score = 100
    elif resume_years >= required_years:
        exp_score = 100
    elif resume_years > 0:
        exp_score = (resume_years / required_years) * 100
    else:
        exp_score = 20  # Base score for no experience data

    # --- Education Match (20% weight) ---
    edu_score = 70  # Default if no education data
    if resume_education:
        degree_levels = {"phd": 100, "doctorate": 100, "master": 90, "mba": 90,
                         "m.s": 90, "m.tech": 90, "bachelor": 75, "b.s": 75,
                         "b.tech": 75, "b.e": 75, "associate": 60, "diploma": 50}
        max_degree_score = 0
        for edu in resume_education:
            degree_text = edu.get("degree", "").lower()
            for key, score in degree_levels.items():
                if key in degree_text:
                    max_degree_score = max(max_degree_score, score)
        if max_degree_score > 0:
            edu_score = max_degree_score

    # --- Weighted Overall Score ---
    overall_score = round(
        (skill_score * 0.50) + (exp_score * 0.30) + (edu_score * 0.20), 1
    )

    # --- Recommendation ---
    if overall_score >= 80:
        recommendation = "Strong Fit"
        recommendation_emoji = "🟢"
    elif overall_score >= 60:
        recommendation = "Partial Fit"
        recommendation_emoji = "🟡"
    else:
        recommendation = "Needs Improvement"
        recommendation_emoji = "🔴"

    # --- Top improvements ---
    improvements = []
    if missing_skills:
        top_missing = list(missing_skills)[:3]
        improvements.append(f"Add these missing skills to your resume: {', '.join(top_missing)}")
    if resume_years < required_years:
        improvements.append(f"The role requires {required_years}+ years. Highlight projects to bridge the gap.")
    if edu_score < 75:
        improvements.append("Consider adding relevant certifications to strengthen your education section.")
    if not improvements:
        improvements.append("Your profile is a great match! Consider tailoring your summary for this specific role.")

    return {
        "overall_score": overall_score,
        "skill_score": round(skill_score, 1),
        "experience_score": round(exp_score, 1),
        "education_score": round(edu_score, 1),
        "matched_skills": sorted(list(matched_skills)),
        "missing_skills": sorted(list(missing_skills)),
        "extra_skills": sorted(list(extra_skills)),
        "recommendation": recommendation,
        "recommendation_emoji": recommendation_emoji,
        "improvements": improvements[:3],
        "skill_match_pct": round(skill_score, 1),
        "total_required": len(job_skills_lower),
        "total_matched": len(matched_skills),
    }


def score_resume_for_feedback(resume_skills: list, resume_text: str,
                               resume_education: list, resume_years: float) -> dict:
    """
    Generate a general resume quality feedback score (not against a specific job).
    """
    score = 50  # Base score
    feedback = []
    sections = {"skills": False, "experience": False, "education": False, "summary": False}

    # Check resume length
    word_count = len(resume_text.split())
    if word_count < 100:
        feedback.append({"section": "Overall", "type": "warning", "message": "Resume is too short. Aim for 400-800 words."})
    elif word_count > 1200:
        feedback.append({"section": "Overall", "type": "warning", "message": "Resume is too long. Keep it concise (1-2 pages)."})
    else:
        score += 10
        feedback.append({"section": "Overall", "type": "success", "message": f"Good length ({word_count} words)."})

    # Check skills
    if len(resume_skills) >= 8:
        score += 15
        sections["skills"] = True
        feedback.append({"section": "Skills", "type": "success", "message": f"Strong skills section ({len(resume_skills)} skills detected)."})
    elif len(resume_skills) >= 4:
        score += 8
        sections["skills"] = True
        feedback.append({"section": "Skills", "type": "tip", "message": f"Add more relevant skills. Currently found: {len(resume_skills)}."})
    else:
        feedback.append({"section": "Skills", "type": "warning", "message": "Skills section is weak. Add technical and soft skills."})

    # Check education
    if resume_education and len(resume_education) > 0:
        score += 10
        sections["education"] = True
        feedback.append({"section": "Education", "type": "success", "message": "Education section detected."})
    else:
        feedback.append({"section": "Education", "type": "warning", "message": "No education details found. Add your degree info."})

    # Check experience
    if resume_years > 0:
        score += 10
        sections["experience"] = True
        feedback.append({"section": "Experience", "type": "success", "message": f"Experience: ~{resume_years} years detected."})
    else:
        feedback.append({"section": "Experience", "type": "tip", "message": "Add work experience with dates to improve your score."})

    # Check for action verbs
    action_verbs = ["led", "managed", "developed", "designed", "implemented", "built",
                     "created", "improved", "optimized", "launched", "delivered", "achieved"]
    found_verbs = [v for v in action_verbs if v in resume_text.lower()]
    if len(found_verbs) >= 3:
        score += 5
        feedback.append({"section": "Experience", "type": "success", "message": "Good use of action verbs."})
    else:
        feedback.append({"section": "Experience", "type": "tip", "message": "Use more action verbs: Led, Developed, Improved, Delivered."})

    score = min(100, score)

    # Strength rating
    if score >= 85:
        strength = "Excellent"
    elif score >= 70:
        strength = "Strong"
    elif score >= 50:
        strength = "Average"
    else:
        strength = "Weak"

    return {
        "ats_score": score,
        "strength": strength,
        "feedback": feedback,
        "sections_found": sections,
        "word_count": word_count,
        "skills_count": len(resume_skills),
    }
