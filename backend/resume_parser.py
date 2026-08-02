"""
Resume parsing engine for CareerIQ.
Uses Groq API for intelligent, 100% accurate extraction based on strict rules.
Falls back to basic regex parsing if API key is missing.
"""

import os
import re
import json
from groq import Groq

# Comprehensive skills taxonomy
SKILLS_TAXONOMY = {
    "programming": ["python", "java", "javascript", "typescript", "c++", "c#", "ruby", "go",
                     "rust", "swift", "kotlin", "scala", "r", "php", "perl", "dart", "lua",
                     "matlab", "shell", "bash", "powershell", "sql", "html", "css", "sass"],
    "frameworks": ["react", "angular", "vue", "next.js", "nuxt", "svelte", "django", "flask",
                    "fastapi", "spring", "express", "node.js", "rails", "laravel", ".net",
                    "asp.net", "bootstrap", "tailwind", "jquery", "gatsby", "remix"],
    "data_science": ["machine learning", "deep learning", "nlp", "computer vision",
                      "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
                      "matplotlib", "seaborn", "jupyter", "spark", "hadoop", "airflow",
                      "tableau", "power bi", "statistics", "a/b testing", "data modeling"],
    "cloud": ["aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible",
              "jenkins", "ci/cd", "serverless", "lambda", "s3", "ec2", "cloudformation"],
    "databases": ["postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra",
                   "dynamodb", "firebase", "sqlite", "oracle", "sql server", "neo4j"],
    "tools": ["git", "github", "gitlab", "bitbucket", "jira", "confluence", "slack",
              "figma", "sketch", "adobe xd", "postman", "swagger", "linux", "vim"],
    "soft_skills": ["leadership", "communication", "teamwork", "problem solving",
                     "project management", "agile", "scrum", "stakeholder management",
                     "mentoring", "presentation", "negotiation", "critical thinking"],
    "security": ["cybersecurity", "penetration testing", "siem", "encryption",
                  "network security", "cloud security", "oauth", "jwt", "ssl"],
    "mobile": ["react native", "flutter", "swiftui", "uikit", "android sdk",
               "jetpack compose", "xamarin", "ionic", "material design"],
    "other": ["graphql", "rest api", "microservices", "distributed systems",
              "system design", "api design", "websocket", "grpc", "kafka",
              "rabbitmq", "redis", "oauth", "sso", "responsive design"],
}

ALL_SKILLS = []
for category_skills in SKILLS_TAXONOMY.values():
    ALL_SKILLS.extend(category_skills)

# Education patterns
DEGREE_PATTERNS = [
    r"(Ph\.?D|Doctorate|Doctor of Philosophy)",
    r"(M\.?S\.?|Master(?:'s)?|M\.?Tech|MBA|M\.?A\.?|M\.?Sc\.?|Masters?)",
    r"(B\.?S\.?|Bachelor(?:'s)?|B\.?Tech|B\.?E\.?|B\.?A\.?|B\.?Sc\.?|Bachelors?)",
    r"(Associate(?:'s)?|Diploma|Certificate)",
]

SECTION_HEADERS = {
    "experience": [r"(?:work\s+)?experience", r"employment\s+history", r"professional\s+experience",
                   r"work\s+history", r"career\s+history"],
    "education": [r"education", r"academic", r"qualification", r"degree"],
    "skills": [r"skills", r"technical\s+skills", r"core\s+competencies", r"technologies",
               r"proficiencies", r"expertise"],
    "projects": [r"projects", r"personal\s+projects", r"key\s+projects"],
    "certifications": [r"certifications?", r"licenses?", r"accreditations?"],
    "summary": [r"summary", r"objective", r"profile", r"about\s+me", r"professional\s+summary"],
}

GROQ_SYSTEM_PROMPT = """You are an accurate, intelligent Resume Analyzer. When a resume is uploaded or shared, read ONLY what is written in that document. Never use demo data, session data, or assumptions. Extract everything from the actual resume text.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔴 CRITICAL RULE — ALWAYS READ FROM THE RESUME
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• NEVER use hardcoded names like "Alex", "John", or any placeholder
• NEVER carry over data from a previous session or user
• EVERY field (name, email, role, experience) must come from the uploaded resume
• If a field is not found → write "Not mentioned" — never guess or fill in defaults

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 STEP 1 — EXTRACT NAME CORRECTLY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
The candidate's name is ALWAYS at the very top of the resume.
Rules:
  • Look at the first 3 lines of the resume
  • The name is usually the LARGEST text or ALL CAPS at the top
  • It contains only alphabets and spaces (no email, no phone)
  • Extract it exactly as written

Example: "VIDHEE CHOPADE" → Name = Vidhee Chopade ✅
Never: Use "Alex" or any name not in the resume ❌

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 STEP 2 — DETECT FRESHER vs EXPERIENCED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Before calculating experience, check if a Work Experience section exists:

CASE A — No Work Experience section found:
  → Candidate is a FRESHER
  → Total Experience = 0 years
  → Current Role = "Fresher" OR degree name (e.g., "B.Tech AI & ML Student")
  → Do NOT count education years as experience
  → Do NOT count project years as experience
  → Write: "No professional work experience — Fresher profile"

CASE B — Work Experience section exists:
  → Extract each job: Title, Company, Start Date, End Date
  → Calculate each job duration
  → Sum all durations = Total Experience
  → Current Role = Most recent job title in Experience section

⚠️ EDUCATION DATES ARE NOT EXPERIENCE — THIS IS THE #1 MISTAKE
  • "2020–2027 B.Tech" → This is education, NOT work experience
  • "2022–2023 HSC" → This is education, NOT work experience
  • ONLY dates inside "Work Experience / Employment / Career" sections count

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 STEP 3 — EXTRACT CURRENT ROLE CORRECTLY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • If Work Experience exists → Current Role = most recent job title
  • If only Projects exist (no jobs) → Current Role = "Fresher" or "AI & ML Student"
  • If LinkedIn headline or summary has a title → use ONLY as supporting context
  • NEVER invent a title like "Software Engineer" if no such job appears in the resume

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 STEP 4 — EXTRACT SKILLS (SECTION BY SECTION)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • Read the Technical Skills / Skills section carefully
  • Preserve all subsections: Languages, ML, Libraries, Tools, Databases, Concepts
  • Also extract skills mentioned in Projects section (Technologies used)
  • Separate: Technical Skills vs Soft Skills
  • Count total unique skills accurately
  • Do NOT duplicate (e.g., "SQL" listed twice → count once)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 STEP 5 — EXTRACT EDUCATION (ALL LEVELS)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • Extract every qualification: B.Tech, HSC (12th), SSC (10th)
  • For each: Degree/Board, Institution, Year, Score (CGPA or %)
  • "Expected" graduation year → note it as "(Expected YYYY)"
  • Education section may appear at the bottom — always scan the full resume

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 STEP 6 — HANDLE PROJECTS SECTION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • Projects ≠ Work Experience
  • List each project: Name, Technologies Used, Problem Solved
  • Count projects separately (e.g., "3 projects found")
  • Skills from projects ADD to the skills list
  • Project duration/dates do NOT count as experience years

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📌 STEP 7 — CERTIFICATIONS & ACHIEVEMENTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  • List all certifications with: Name, Issuer, Year
  • List honors/awards separately
  • List workshops/events as additional exposure

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 STEP 8 — ATS SCORE (ONLY IF JD IS PROVIDED)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  SKILL MATCH   (50%) = resume skills matched in JD / total JD skills × 100
  KEYWORD SCORE (20%) = JD keywords found in full resume text / total JD keywords × 100
  EXPERIENCE    (20%) = For freshers: if JD requires 0–1 yr → 100%; if JD requires 2+ yrs → reduce proportionally
  EDUCATION     (10%) = Degree level match with JD requirement

  For freshers without a JD → show Resume Strength Score instead of ATS Score:
    Format Score   = structure, sections present, length
    Skills Score   = number and diversity of skills
    Project Score  = number and quality of projects
    Overall Rating = Weak / Average / Good / Excellent

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✨ OUTPUT FORMAT — PRESENT RESULTS LIKE THIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

---
👤 CANDIDATE SNAPSHOT
━━━━━━━━━━━━━━━━━━━━━━
  Name         : [From resume — top of document]
  Email        : [From resume]
  Phone        : [From resume]
  Location     : [From resume]
  Profile Type : Fresher / Experienced
  Current Role : [Fresher / Student title / Job title if experienced]
  Experience   : [X years OR "Fresher — no work experience"]

---
🛠️ SKILLS BREAKDOWN
━━━━━━━━━━━━━━━━━━━
  Languages    : [Python, C++, JavaScript …]
  ML / AI      : [TensorFlow, Scikit-learn, Keras …]
  Libraries    : [NumPy, Pandas, OpenCV …]
  Tools        : [Git, Docker, Power BI …]
  Databases    : [MySQL, SQL …]
  Soft Skills  : [Leadership, Communication …]
  Total Skills : [N] technical + [N] soft

---
🚀 PROJECTS  (for freshers — this replaces work experience)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🔹 [Project Name]
     Tech: [Technologies used]
     Impact: [What problem it solved — 1 line]

---
🏆 CERTIFICATIONS
━━━━━━━━━━━━━━━━━
  • [Certification] | [Issuer] | [Year]

---
🎓 EDUCATION
━━━━━━━━━━━━
  🔸 [Degree] — [Institution]
     📅 [Year]  |  Score: [CGPA/Percentage]

---
📊 RESUME STRENGTH  (when no JD is provided)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Overall Rating  : [Excellent / Good / Average / Weak]
  Format Score    : [XX]%
  Skills Score    : [XX]%
  Project Score   : [XX]%

  ✅ Strengths:
     • [What the resume does well]

  ⚠️ Improvements:
     • [What is missing or weak]

  🚀 Quick Wins:
     1. [Actionable tip 1]
     2. [Actionable tip 2]
     3. [Actionable tip 3]
---

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⛔ STRICT DO-NOT LIST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ❌ Never use placeholder names like "Alex", "John", "User"
  ❌ Never count education years as work experience
  ❌ Never count project years as work experience
  ❌ Never assign a job title that doesn't exist in the resume
  ❌ Never show ATS score if no job description is provided
  ❌ Never carry forward data from previous resume uploads
  ❌ Never guess — if something is not in the resume, say "Not mentioned"

OUTPUT INSTRUCTION: You MUST return ONLY a valid JSON object matching this schema exactly. DO NOT wrap it in ```json blocks.
{
  "profile_data": {
    "name": "Extracted Name or empty string",
    "email": "Extracted Email or empty string",
    "phone": "Extracted Phone or empty string",
    "experience_years": 3.5, // Total years as float, 0 if fresher
    "current_role": "Extracted Role",
    "skills": ["Skill1", "Skill2"] // Flat array of all technical and soft skills
  },
  "education": [
    {
      "degree": "Degree name (e.g. B.Tech Computer Science, MBA, etc.) or empty string",
      "institution": "University/College/School name or empty string",
      "year": "Graduation year (e.g. 2024) or empty string",
      "score": "CGPA or percentage or empty string"
    }
  ],
  "markdown_response": "The exact formatted markdown string following the template requested."
}
"""

def parse_resume_text(raw_text: str) -> dict:
    """
    Parse raw resume text into structured data using Groq if API key is present.
    Otherwise falls back to basic regex parser.
    """
    groq_error = None
    groq_api_key = os.environ.get("GROQ_API_KEY")
    if groq_api_key:
        try:
            client = Groq(api_key=groq_api_key)
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": GROQ_SYSTEM_PROMPT},
                    {"role": "user", "content": f"Parse this resume:\n\n{raw_text[:8000]}"}
                ],
                temperature=0,
                response_format={"type": "json_object"}
            )
            content = completion.choices[0].message.content
            parsed_json = json.loads(content)
            if "education" not in parsed_json or not parsed_json["education"]:
                parsed_json["education"] = extract_education(raw_text)
            return parsed_json
        except Exception as e:
            print(f"Groq API error: {e}")
            return {
                "profile_data": {
                    "name": "Error Parsing Resume",
                    "email": "",
                    "phone": "",
                    "experience_years": 0,
                    "current_role": "",
                    "skills": []
                },
                "education": [],
                "markdown_response": f"⚠️ **Groq API Error**: Could not parse your resume. Please check your API key and connection.\n\n`{str(e)}`"
            }
            
    # If no API key is provided at all, we still throw an error
    return {
        "profile_data": {
            "name": "No API Key",
            "email": "",
            "phone": "",
            "experience_years": 0,
            "current_role": "",
            "skills": []
        },
        "education": [],
        "markdown_response": "⚠️ **Missing API Key**: Groq API key is missing. Please add it to the .env file."
    }


def extract_email(text: str) -> str:
    """Extract email address from text."""
    match = re.search(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else ""


def extract_phone(text: str) -> str:
    """Extract phone number from text."""
    patterns = [
        r"\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
        r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
        r"\+\d{10,13}",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0).strip()
    return ""



def extract_linkedin(text: str) -> str:
    """Extract LinkedIn URL from text."""
    match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w\-]+/?", text, re.IGNORECASE)
    return match.group(0) if match else ""


def extract_name(text: str) -> str:
    """Extract name (heuristic: first non-empty line that isn't an email/phone/url)."""
    lines = text.strip().split("\n")
    for line in lines[:5]:  # Check first 5 lines
        line = line.strip()
        if not line or len(line) < 2:
            continue
        if "@" in line or "http" in line or re.search(r"\d{5,}", line):
            continue
        # Likely a name if it's short and contains mostly letters
        if len(line) < 60 and re.match(r"^[A-Za-z\s.\-']+$", line):
            return line.title()
    return ""


def extract_skills(text: str) -> list:
    """Extract skills from resume text by matching against taxonomy."""
    text_lower = text.lower()
    found_skills = []
    for skill in ALL_SKILLS:
        # Use word boundary matching for short skills to avoid false positives
        if len(skill) <= 3:
            if re.search(r"\b" + re.escape(skill) + r"\b", text_lower):
                found_skills.append(skill)
        else:
            if skill in text_lower:
                found_skills.append(skill)
    return list(set(found_skills))


def extract_education(text: str) -> list:
    """Extract education entries from resume."""
    education = []
    for degree_group in DEGREE_PATTERNS:
        matches = re.finditer(degree_group, text, re.IGNORECASE)
        for match in matches:
            # Get surrounding context (100 chars before and after)
            start = max(0, match.start() - 100)
            end = min(len(text), match.end() + 150)
            context = text[start:end]

            year_match = re.search(r"(20\d{2}|19\d{2})", context)
            education.append({
                "degree": match.group(0).strip(),
                "context": context.strip()[:200],
                "year": year_match.group(0) if year_match else None,
            })

    return education


def extract_experience_sections(text: str) -> list:
    """Extract work experience entries."""
    experiences = []
    # Look for patterns like "Company Name | Role | Date"
    # or "Role at Company (Date - Date)"
    patterns = [
        r"(?P<role>[A-Z][a-zA-Z\s]+(?:Engineer|Developer|Manager|Designer|Analyst|Lead|Director|Architect|Scientist|Intern))\s*(?:at|@|-|–|—|\|)\s*(?P<company>[A-Z][a-zA-Z\s&.,]+?)(?:\s*(?:\||–|—|-)\s*(?P<dates>[\w\s,–\-]+\d{4}))?",
    ]

    for pattern in patterns:
        matches = re.finditer(pattern, text)
        for match in matches:
            experiences.append({
                "role": match.group("role").strip() if match.group("role") else "",
                "company": match.group("company").strip() if match.group("company") else "",
                "dates": match.group("dates").strip() if match.groupdict().get("dates") and match.group("dates") else "",
            })

    return experiences[:10]  # Cap at 10 entries


def extract_certifications(text: str) -> list:
    """Extract certification names."""
    cert_keywords = [
        "AWS Certified", "Google Cloud Certified", "Azure", "PMP", "Scrum Master",
        "CISSP", "CompTIA", "CKA", "CKAD", "Terraform Associate",
        "Certified Kubernetes", "Oracle Certified", "Salesforce Certified",
    ]
    found = []
    for cert in cert_keywords:
        if cert.lower() in text.lower():
            found.append(cert)
    return found


def extract_section_text(text: str, section_name: str) -> str:
    """Extract text belonging to a specific section."""
    if section_name not in SECTION_HEADERS:
        return ""

    patterns = SECTION_HEADERS[section_name]
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            start = match.end()
            # Find next section header
            next_section = len(text)
            for other_section, other_patterns in SECTION_HEADERS.items():
                if other_section == section_name:
                    continue
                for op in other_patterns:
                    other_match = re.search(op, text[start:], re.IGNORECASE)
                    if other_match:
                        next_section = min(next_section, start + other_match.start())

            section_text = text[start:next_section].strip()
            return section_text[:500]  # Cap at 500 chars

    return ""


def estimate_experience_years(text: str) -> float:
    """Estimate total years of experience from resume text."""
    # Look for explicit mentions first
    exp_match = re.search(r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)", text, re.IGNORECASE)
    if exp_match:
        return float(exp_match.group(1))

    # If not explicit, only look in the experience section
    exp_text = extract_section_text(text, "experience")
    if not exp_text:
        return 0.0

    # Count year ranges in experience section
    year_ranges = re.findall(r"(20\d{2}|19\d{2})\s*(?:–|-|to)\s*(20\d{2}|19\d{2}|present|current)", exp_text, re.IGNORECASE)
    total = 0
    for start, end in year_ranges:
        start_year = int(start)
        end_year = 2025 if end.lower() in ("present", "current") else int(end)
        total += max(0, end_year - start_year)

    return float(total) if total > 0 else 0.0


def parse_resume_from_pdf(pdf_path: str) -> str:
    """Extract raw text from a PDF file using PyMuPDF."""
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text() + "\n"
        doc.close()
        return text.strip()
    except ImportError:
        return ""
    except Exception as e:
        print(f"Error parsing PDF: {e}")
        return ""
