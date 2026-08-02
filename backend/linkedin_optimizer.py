"""
LinkedIn profile optimizer for CareerIQ.
Generates optimized headlines and summaries for target roles.
"""


def optimize_linkedin(user_name: str, current_skills: list, target_role: str,
                       experience_years: float = 0) -> dict:
    """Generate optimized LinkedIn headline and summary."""
    top_skills = current_skills[:5] if current_skills else ["Technology"]
    skills_text = " | ".join(s.title() for s in top_skills[:3])

    # Generate headline options
    headlines = []
    if experience_years >= 5:
        headlines = [
            f"Senior {target_role} | {skills_text} | Driving Impact at Scale",
            f"{target_role} | {int(experience_years)}+ Years | {skills_text}",
            f"Experienced {target_role} | {' & '.join(s.title() for s in top_skills[:2])} Expert",
        ]
    elif experience_years >= 2:
        headlines = [
            f"{target_role} | {skills_text} | Building What Matters",
            f"{target_role} | Passionate About {top_skills[0].title() if top_skills else 'Tech'} | {int(experience_years)}+ Years",
            f"Aspiring {target_role} | {skills_text}",
        ]
    else:
        headlines = [
            f"Aspiring {target_role} | {skills_text} | Open to Opportunities",
            f"{target_role} | {skills_text} | Eager to Learn & Build",
            f"Recent Graduate | Aspiring {target_role} | {skills_text}",
        ]

    # Generate summary
    summary = f"Passionate {target_role.lower()} with "
    if experience_years > 0:
        summary += f"{int(experience_years)}+ years of experience "
    else:
        summary += "a strong foundation "
    summary += f"in {', '.join(s.title() for s in top_skills[:4])}. "
    summary += f"I thrive on solving complex problems and building impactful solutions. "
    summary += f"Currently seeking opportunities where I can leverage my skills in {top_skills[0].title() if top_skills else 'technology'} "
    summary += f"to drive meaningful results.\n\n"
    summary += f"🔧 Core Skills: {', '.join(s.title() for s in top_skills)}\n"
    summary += f"🎯 Open to: {target_role} roles\n"
    summary += f"📍 Let's connect and build something great together!"

    tips = [
        "Add a professional headshot — profiles with photos get 21x more views.",
        "Request recommendations from colleagues who can speak to your impact.",
        "Share industry content weekly to boost your visibility.",
        f"Add '{target_role}' as a keyword in your Experience section titles.",
        "List certifications and relevant courses in the Licenses section.",
    ]

    return {
        "headlines": headlines,
        "summary": summary,
        "tips": tips,
    }
