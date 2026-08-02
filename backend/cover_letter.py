"""
Cover letter generator for CareerIQ.
Template-based generation using resume data + job description.
"""


def generate_cover_letter(user_name: str, user_skills: list, user_experience: float,
                           job_title: str, company: str, job_skills: list = None,
                           tone: str = "professional") -> dict:
    """Generate a cover letter based on resume data and job details."""
    matched_skills = []
    if user_skills and job_skills:
        user_lower = set(s.lower() for s in user_skills)
        job_lower = set(s.lower() for s in job_skills)
        matched_skills = sorted(list(user_lower & job_lower))

    # Select top skills to highlight
    highlight_skills = matched_skills[:4] if matched_skills else user_skills[:4]
    skills_text = ", ".join(highlight_skills[:-1]) + f" and {highlight_skills[-1]}" if len(highlight_skills) > 1 else (highlight_skills[0] if highlight_skills else "relevant technologies")

    exp_text = f"{int(user_experience)}+ years" if user_experience > 0 else "hands-on"

    if tone == "conversational":
        opening = f"Hi {company} team,\n\nI'm excited to apply for the {job_title} role — it's exactly the kind of challenge I've been looking for!"
        closing = f"I'd love to chat more about how I can contribute to {company}'s mission. Looking forward to hearing from you!\n\nBest,\n{user_name}"
    else:
        opening = f"Dear Hiring Manager,\n\nI am writing to express my strong interest in the {job_title} position at {company}. With {exp_text} of experience and deep expertise in {skills_text}, I am confident I would be a valuable addition to your team."
        closing = f"I welcome the opportunity to discuss how my background and skills can contribute to {company}'s continued success. Thank you for considering my application.\n\nSincerely,\n{user_name}"

    body = f"Throughout my career, I have developed strong proficiency in {skills_text}. "
    if user_experience >= 3:
        body += f"With {exp_text} of experience, I have consistently delivered impactful results in fast-paced environments. "
    body += f"I am particularly drawn to {company}'s innovative approach and believe my technical skills and collaborative mindset make me an excellent fit for this role."

    if matched_skills:
        body += f"\n\nI noticed the {job_title} role requires expertise in {', '.join(matched_skills[:3])} — areas where I have demonstrated strong proficiency through hands-on project work and professional experience."

    cover_letter = f"{opening}\n\n{body}\n\n{closing}"

    return {
        "cover_letter": cover_letter,
        "matched_skills": matched_skills,
        "tone": tone,
        "word_count": len(cover_letter.split()),
    }
