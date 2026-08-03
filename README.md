# 🧠 CareerIQ – AI Career Assistant & Job Matcher

CareerIQ is an AI-powered career assistant designed to help users optimize their resumes for ATS compatibility, practice for mock interviews, get personalized career roadmaps, and receive LLM-powered job recommendations through a Retrieval-Augmented Generation (RAG) pipeline.

The system integrates Artificial Intelligence with modern web technologies to provide intelligent career coaching and automated resume analysis.

---
## Link of chatbot 
* https://careeriq-fraf.onrender.com/
## 🚀 Features

* **AI-based Resume Parser & ATS Scorer**: Extract text and skills from uploaded PDFs and evaluate formatting, skill density, and experience match.
* **LLM & RAG-based Job Recommendation System**: Retrieves job openings from the SQLite database using TF-IDF similarity and ranks them with Groq LLM to explain matches.
* **Interactive Mock Interview Coach**: Conduct practice sessions with technical and behavioral questions and receive instant scoring.
* **Personalized Career Roadmap Generator**: Creates custom skill pathways, learning timelines, and milestone tracking for target roles.
* **Cover Letter & LinkedIn Optimizer**: Instantly drafts tailored cover letters and optimized LinkedIn headlines and summaries.
* **User Profiling & Onboarding System**: Tracks user demographics, experience, location, and dynamically extracted skills.

---

## 🧠 Technologies Used

### Frontend
* React.js
* Vite
* Recharts (for analytics and salary metrics)
* HTML5
* CSS3

### Backend
* Python
* Flask (WSGI Web Server)
* Flask-SQLAlchemy (ORM)
* spaCy (NLP & keyword processing)
* scikit-learn (TF-IDF retrieval vectorization)
* PyMuPDF (PDF text extraction)

### AI Integration
* Groq LLM API (`llama-3.3-70b-versatile` model)

### Database
* SQLite

### Version Control
* Git
* GitHub

---

## 📂 Project Structure

```text
chatbot/
├── backend/
│   ├── seed_data/               # Initial database seeding files (jobs.json, salary_data.json)
│   ├── routes/                  # API routes (chat.py, resume.py, user.py, interview.py, jobs.py)
│   ├── app.py                   # Main Flask application factory
│   ├── models.py                # Database models
│   ├── database.py              # DB seeder and initializer
│   ├── intent_detector.py       # Rule-based and pattern matching intent analyzer
│   ├── rag_engine.py            # RAG pipeline for job search and matching
│   ├── career_advisor.py        # Groq-powered career growth advisor
│   ├── ats_engine.py            # ATS parsing and scoring rules
│   ├── config.py                # Flask environment config
│   ├── requirements.txt         # Python packages
│   └── .env                     # Local API keys (GROQ_API_KEY)
│
├── frontend/
│   ├── src/
│   │   ├── components/          # Sidebar, ChatInput, ChatMessage, OnboardingModal
│   │   ├── hooks/               # React hooks (useChat, useUser)
│   │   ├── utils/               # Fetch request wrapper (api.js)
│   │   ├── App.jsx              # Core React view coordinator
│   │   ├── index.css            # Stylesheets and theme tokens
│   │   └── main.jsx             # React DOM entry point
│   ├── package.json             # NPM package scripts
│   └── vite.config.js           # Vite server settings
│
└── README.md                    # Project documentation
```

---

## ⚙️ How to Run the Project

### 1️⃣ Run Backend
1. Navigate to the `backend` folder:
   ```bash
   cd backend
   ```
2. Activate the virtual environment:
   * **On macOS/Linux:**
     ```bash
     source ../venv/bin/activate
     ```
   * **On Windows:**
     ```powershell
     ..\venv\Scripts\Activate.ps1
     ```
3. Run the Flask development server:
   ```bash
   python app.py
   ```
   * Backend will run at: **`http://localhost:5001`**

### 2️⃣ Run Frontend
1. Navigate to the `frontend` folder:
   ```bash
   cd ../frontend
   ```
2. Install npm dependencies:
   ```bash
   npm install
   ```
3. Start the React development server:
   ```bash
   npm run dev
   ```
   * Frontend will run at: **`http://localhost:5173`**

---

## 📊 Application Modules

### 🏋 Resume Parser & ATS Scorer
Parses resumes in PDF format, extracts core skills and years of experience, and evaluates them against recruiter standard metrics to generate an ATS compatibility score.

### 🥗 Job Recommendations (RAG)
Computes similarity between the candidate's profile and database jobs using TF-IDF cosine similarity, and passes the matches to LLaMA 3.3 via Groq to explain fit and missing skills.

### 🤖 Career Advisor & Roadmaps
Generates step-by-step career path guidelines, milestones, recommended courses, and professional certifications customized for the user's targeted career path.

### 🗣 Mock Interview Prep
Starts a mock interview session for a specified target role, presenting technical and behavioral questions, evaluating user answers in real-time.

### 👤 User Profile
Captures user state dynamically:
* Name
* Target Role
* Experience Years
* Location
* Extracted and Manual Skills

---

## 🎯 Future Improvements

* Add user authentication system (login and signup flow)
* Add interactive job application kanban tracking dashboard
* Integrate third-party job board APIs (LinkedIn, Indeed) for live postings
* Deploy application on cloud hosting platforms (AWS, Heroku)
* Support voice-based mock interviews using Web Speech API

---

## 📌 Project Type
Academic AI Project  
B.Tech – Artificial Intelligence & Machine Learning

---

## 📜 License
This project is developed for educational and academic purposes only.
