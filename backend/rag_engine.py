"""
LLM & RAG Recommendation Engine for CareerIQ.
Retrieves matching jobs using TF-IDF cosine similarity and uses Groq to generate matching insights.
"""

import os
import json
from datetime import datetime, timezone
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from groq import Groq
from models import db, Job, User, Skill

GROQ_RAG_PROMPT = """You are an expert AI Career Coach and Recruiter for CareerIQ.
Analyze the user's fit for the retrieved job opportunities based on their profile.

Evaluate each job individually and generate:
1. A conversational overall summary message explaining why these jobs match the user's profile, highlights of their strengths, and specific actions they should take (e.g., upskilling recommendations).
2. A single concise sentence explaining "why_this_job" for each specific opportunity.

You MUST return ONLY a valid JSON object matching this exact structure (no markdown wrapper):
{
  "message": "Conversational markdown summary comparing the options, detailing strengths, missing skills, and how to apply.",
  "jobs": [
    {
      "job_id": 1,
      "match_score": 85, // integer percentage (0-100) based on fit
      "why_this_job": "A concise 1-sentence explanation of why this role matches their background (e.g., 'Leverages your 3 years of React experience in a remote environment')."
    }
  ]
}
"""


def get_rag_job_recommendations(user_id: int, limit: int = 3) -> dict:
    """
    RAG Pipeline:
    1. Retrieve User profile & skills.
    2. Retrieve all Jobs from database.
    3. Use TF-IDF and Cosine Similarity to find top matches (Retrieval).
    4. Inject matches and user profile into Groq LLM (Augmentation).
    5. Generate personalized conversational match explanations (Generation).
    """
    user = User.query.get(user_id)
    if not user:
        return {"message": "User not found.", "jobs": []}

    user_skills = [s.skill_name for s in user.skills]
    
    # 1. Retrieve all jobs from database
    jobs = Job.query.all()
    if not jobs:
        return {
            "message": "No jobs found in the database. Please check back later!",
            "jobs": []
        }

    # 2. Build corpus for TF-IDF retrieval
    corpus = []
    job_map = {}
    for i, job in enumerate(jobs):
        # Build text representation of the job
        job_skills = ", ".join(job.required_skills or [])
        doc = f"Title: {job.title}\nCompany: {job.company}\nDescription: {job.description}\nSkills: {job_skills}\nLocation: {job.location}"
        corpus.append(doc)
        job_map[i] = job

    # 3. Create user query document
    user_query = f"Target Role: {user.target_role or ''}\nSkills: {', '.join(user_skills)}\nLocation: {user.location or ''}\nExperience: {user.experience_years or 0} years"

    # Compute TF-IDF similarities
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(corpus + [user_query])
    
    # Cosine similarity between user query (last doc) and all jobs
    similarities = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1])[0]
    
    # Get top K indices sorted by similarity score
    top_indices = sorted(range(len(similarities)), key=lambda idx: similarities[idx], reverse=True)[:limit]
    
    retrieved_jobs = []
    for idx in top_indices:
        job = job_map[idx]
        sim_score = similarities[idx]
        
        # Calculate skill overlaps
        job_skills_set = set(s.lower() for s in (job.required_skills or []))
        user_skills_set = set(s.lower() for s in user_skills)
        matched_skills = sorted(list(user_skills_set & job_skills_set))
        missing_skills = sorted(list(job_skills_set - user_skills_set))

        # Basic programmatic match score as fallback/base
        base_match_score = int(sim_score * 100)
        # Ensure it's in a reasonable range
        base_match_score = min(98, max(30, base_match_score))
        
        retrieved_jobs.append({
            "job_obj": job,
            "base_score": base_match_score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "text_representation": corpus[idx]
        })

    # 4. Invoke LLM for Generation if API key is present
    groq_api_key = os.environ.get("GROQ_API_KEY")
    if groq_api_key:
        try:
            client = Groq(api_key=groq_api_key)
            
            # Format retrieved context for the prompt
            context_str = ""
            for item in retrieved_jobs:
                job = item["job_obj"]
                context_str += f"--- JOB ID: {job.id} ---\n"
                context_str += item["text_representation"] + "\n\n"

            user_profile_str = f"Name: {user.name}\nTarget Role: {user.target_role}\nExperience: {user.experience_years} years\nLocation: {user.location}\nSkills: {', '.join(user_skills)}"
            
            prompt = f"Candidate Profile:\n{user_profile_str}\n\nRetrieved Jobs:\n{context_str}"
            
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": GROQ_RAG_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )
            
            llm_response = json.loads(completion.choices[0].message.content)
            
            # Match LLM scores back to job cards
            formatted_cards = []
            for item in retrieved_jobs:
                job = item["job_obj"]
                
                # Try to find corresponding entry from LLM response
                llm_job_entry = next((j for j in llm_response.get("jobs", []) if j.get("job_id") == job.id), None)
                
                match_score = llm_job_entry.get("match_score", item["base_score"]) if llm_job_entry else item["base_score"]
                why_this_job = llm_job_entry.get("why_this_job", f"Perfect match for your target role in {job.location}.") if llm_job_entry else f"Good match for your profile."

                formatted_cards.append({
                    "job": job.to_dict(),
                    "match_score": match_score,
                    "breakdown": {
                        "total_score": match_score,
                        "matched_skills": item["matched_skills"],
                        "missing_skills": item["missing_skills"],
                        "why_this_job": why_this_job
                    }
                })

            # Sort cards by match score descending
            formatted_cards.sort(key=lambda x: x["match_score"], reverse=True)

            return {
                "message": llm_response.get("message", "Here are your matching job recommendations!"),
                "jobs": formatted_cards
            }

        except Exception as e:
            print(f"Error calling Groq in RAG Pipeline: {e}")
            # Fall through to fallback logic below

    # --- FALLBACK LOGIC ---
    # Construct a direct response without LLM
    formatted_cards = []
    for item in retrieved_jobs:
        job = item["job_obj"]
        matched_str = ", ".join(item["matched_skills"][:3])
        why = f"Good match based on your overlap with {matched_str}." if item["matched_skills"] else f"Matches your target role of {user.target_role}."
        
        formatted_cards.append({
            "job": job.to_dict(),
            "match_score": item["base_score"],
            "breakdown": {
                "total_score": item["base_score"],
                "matched_skills": item["matched_skills"],
                "missing_skills": item["missing_skills"],
                "why_this_job": why
            }
        })
    
    # Sort cards by match score descending
    formatted_cards.sort(key=lambda x: x["match_score"], reverse=True)

    skills_overlap_msg = ""
    if user_skills:
        skills_overlap_msg = f" by checking your profile against jobs requiring: {', '.join(user_skills[:4])}"

    return {
        "message": f"📊 **Heuristic Job Recommendations**\n\nI searched our database for roles that match your target role of **{user.target_role}** and computed compatibility scores{skills_overlap_msg}. Here are the top matches I retrieved:",
        "jobs": formatted_cards
    }
