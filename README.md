# FastAPI AI Resume Analyzer 🚀

A production-grade, AI-powered Resume Analyzer and ATS (Applicant Tracking System) Matcher built with **FastAPI**, **SQLAlchemy**, **Pydantic v2**, and a modern interactive web dashboard.

---

## ✨ Features

- 📄 **Multi-Format Resume Parsing**: Effortlessly parse `.pdf`, `.docx`, and `.txt` files with automated contact information extraction (Email, Phone, LinkedIn, GitHub).
- 🧠 **Curated Skills Taxonomy**: Detects over 300+ technical, cloud, data, engineering, design, and leadership skills with alias normalization.
- 📊 **Intelligent ATS Scoring Engine**:
  - **Skills Match (40%)**: Jaccard similarity and direct requirement mapping.
  - **Experience Alignment (30%)**: Contextual seniority and domain keyword density.
  - **ATS Formatting (15%)**: Readability, contact completeness, length check, and section structure.
  - **Action Verbs & Impact (15%)**: Action verb density and quantified metric analysis.
- 💡 **AI Narrative & Strategic Advice**: Executive verdict, strengths, weaknesses, and Google X-Y-Z formula bullet point rewrites.
- 🗄️ **Database Persistence**: SQLite database storing resumes, job openings, and detailed match reports.
- 💻 **Modern Web UI**: Responsive Tailwind CSS dashboard with live radial gauges, drag-and-drop file upload, and report history.
- 📖 **Interactive API Documentation**: Swagger UI at `/docs` and ReDoc at `/redoc`.

---

## 🛠️ Project Structure

```
ai-resume-analyzer/
├── app/
│   ├── main.py                   # FastAPI app entrypoint, CORS, lifespan
│   ├── config.py                 # Pydantic Settings
│   ├── database.py               # SQLite + SQLAlchemy session setup
│   ├── models/                   # SQLAlchemy ORM models (Resume, Job, Report)
│   ├── schemas/                  # Pydantic v2 validation schemas
│   ├── services/                 # Core logic (Parser, Skill Extractor, ATS Analyzer, AI Service)
│   ├── routers/                  # API endpoints (/resumes, /jobs, /analyze, /reports, /stats)
│   ├── static/                   # CSS and Vanilla JavaScript
│   └── templates/                # Jinja2 / HTML templates
├── tests/                        # Automated Pytest suite
├── sample_data/                  # Sample resumes and job postings
├── requirements.txt              # Project dependencies
└── README.md
```
In Resume Analyzer the main difference is that we Search for a job too.
---

## 🚀 Quickstart Guide

### 1. Set Up Virtual Environment & Install Dependencies

```bash
# Navigate to project directory
cd C:\Users\support\.gemini\antigravity\scratch\ai-resume-analyzer

# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows PowerShell)
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the Application

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Open in Browser

- 🌐 **Web Dashboard**: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- 📚 **Swagger API Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- 📖 **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🧪 Running Tests

```bash
pytest -v tests/
```

---

## 🔑 REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/resumes/upload` | Upload & parse PDF/DOCX/TXT resume |
| `POST` | `/api/resumes/manual` | Create resume from raw text |
| `GET` | `/api/resumes/` | List all uploaded resumes |
| `GET` | `/api/resumes/{id}` | Get parsed resume details |
| `DELETE`| `/api/resumes/{id}` | Delete a resume |
| `POST` | `/api/jobs/` | Create a job opening & extract skills |
| `GET` | `/api/jobs/` | List all job openings |
| `POST` | `/api/analyze/` | Run ATS match between resume & job |
| `POST` | `/api/analyze/quick`| Quick match without saving to DB |
| `GET` | `/api/reports/` | List all evaluation reports |
| `GET` | `/api/reports/{id}` | Get evaluation report details |
| `GET` | `/api/stats/` | Dashboard statistics & top skill gaps |
| `GET` | `/health` | Application health check |
