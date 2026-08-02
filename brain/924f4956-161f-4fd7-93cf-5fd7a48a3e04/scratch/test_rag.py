import sys
import os

# Add backend directory to path using absolute path
backend_dir = "/Users/vidheeappasochopade/Documents/Antigravity/chatbot/backend"
sys.path.append(backend_dir)
os.chdir(backend_dir)  # Change working directory so config.py dotenv finds .env

from app import create_app
from models import db, User, Job, Skill
from rag_engine import get_rag_job_recommendations

app = create_app()

with app.app_context():
    # 1. Ensure we have a test user or create one
    test_user = User.query.filter_by(email="test_rag@example.com").first()
    if not test_user:
        test_user = User(
            name="RAG Test Candidate",
            email="test_rag@example.com",
            target_role="software engineer",
            experience_years=3.0,
            location="Remote"
        )
        db.session.add(test_user)
        db.session.commit()
        
        # Add some skills
        skills = ["python", "sql", "react", "git"]
        for s in skills:
            db.session.add(Skill(user_id=test_user.id, skill_name=s, source="manual"))
        db.session.commit()
        print(f"Created test user: {test_user.name} (ID: {test_user.id})")
    else:
        print(f"Found existing test user: {test_user.name} (ID: {test_user.id})")

    # 2. Print count of jobs in the database
    job_count = Job.query.count()
    print(f"Number of jobs in database: {job_count}")
    if job_count == 0:
        print("Warning: Database has no jobs! Seed must have failed or not loaded.")
        sys.exit(1)

    # 3. Execute get_rag_job_recommendations
    print("\n--- Executing RAG Job Recommendations ---")
    result = get_rag_job_recommendations(test_user.id, limit=3)
    
    print("\n[RAG Conversational Message]")
    print(result.get("message"))
    
    print("\n[Recommended Job Cards]")
    for card in result.get("jobs", []):
        job = card["job"]
        breakdown = card["breakdown"]
        print(f"- {job['title']} at {job['company']} ({card['match_score']}% match)")
        print(f"  Why: {breakdown['why_this_job']}")
        print(f"  Matched Skills: {breakdown['matched_skills']}")
        print(f"  Missing Skills: {breakdown['missing_skills']}")
        print()

    # 4. Perform basic key validation
    assert "message" in result, "Result missing 'message' key"
    assert "jobs" in result, "Result missing 'jobs' key"
    if result["jobs"]:
        card = result["jobs"][0]
        assert "job" in card, "Card missing 'job' dict"
        assert "match_score" in card, "Card missing 'match_score'"
        assert "breakdown" in card, "Card missing 'breakdown' dict"
        assert "matched_skills" in card["breakdown"], "Breakdown missing 'matched_skills'"
        assert "why_this_job" in card["breakdown"], "Breakdown missing 'why_this_job'"
        
    print("✅ All validation checks passed successfully!")
