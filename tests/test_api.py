import pytest
import io


def test_health_check(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"


def test_dashboard_ui(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.headers["content-type"]
    assert "AI Resume Analyzer" in res.text


def test_create_and_list_job(client):
    payload = {
        "title": "Backend Python Engineer",
        "company": "Tech Corp",
        "experience_level": "Senior",
        "description": "Looking for Python, FastAPI, Docker, and PostgreSQL specialist.",
        "required_skills": ["Python", "FastAPI", "Docker", "PostgreSQL"]
    }
    res = client.post("/api/jobs/", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["title"] == "Backend Python Engineer"
    assert "FastAPI" in data["required_skills"]
    job_id = data["id"]

    # List jobs
    list_res = client.get("/api/jobs/")
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1


def test_upload_resume_txt(client):
    resume_content = b"""
    Jane Doe
    jane.doe@example.com | +1 555-987-6543 | linkedin.com/in/janedoe
    
    Summary:
    Experienced developer with background in Python, FastAPI, and SQL.
    
    Work Experience:
    Software Developer at Startup (2021-2024)
    - Developed backend APIs with FastAPI and Docker.
    
    Skills:
    Python, FastAPI, Docker, PostgreSQL, Git
    """

    res = client.post(
        "/api/resumes/upload",
        files={"file": ("jane_resume.txt", io.BytesIO(resume_content), "text/plain")}
    )
    assert res.status_code == 201
    data = res.json()
    assert data["candidate_name"] == "Jane Doe"
    assert data["email"] == "jane.doe@example.com"
    assert data["id"] > 0


def test_analyze_endpoint_and_reports(client):
    # 1. Create a Job
    job_res = client.post("/api/jobs/", json={
        "title": "FastAPI Developer",
        "company": "NextGen AI",
        "experience_level": "Mid-Level",
        "description": "Requires Python, FastAPI, Docker, AWS, and Redis.",
        "required_skills": ["Python", "FastAPI", "Docker", "AWS", "Redis"]
    })
    job_id = job_res.json()["id"]

    # 2. Upload a Resume
    resume_content = b"""
    Mark R.
    mark.r@example.com | +1 555-333-2222
    
    Experience:
    Backend Engineer | Cloud Solutions
    - Architected microservices with Python and FastAPI.
    - Deployed Docker containers to production.
    
    Skills:
    Python, FastAPI, Docker
    """
    resume_res = client.post(
        "/api/resumes/upload",
        files={"file": ("mark_resume.txt", io.BytesIO(resume_content), "text/plain")}
    )
    resume_id = resume_res.json()["id"]

    # 3. Trigger Analysis
    analyze_res = client.post("/api/analyze/", json={
        "resume_id": resume_id,
        "job_id": job_id
    })
    assert analyze_res.status_code == 201
    analysis_data = analyze_res.json()

    assert analysis_data["overall_score"] > 0
    assert "FastAPI" in analysis_data["matching_skills"]
    assert "AWS" in analysis_data["missing_skills"]
    assert analysis_data["ai_summary"] is not None
    report_id = analysis_data["id"]

    # 4. Get Report
    get_rep = client.get(f"/api/reports/{report_id}")
    assert get_rep.status_code == 200
    assert get_rep.json()["candidate_name"] == "Mark R."

    # 5. Check Stats
    stats_res = client.get("/api/stats/")
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total_resumes"] >= 1
    assert stats["total_jobs"] >= 1
    assert stats["total_analyses"] >= 1


def test_quick_analyze(client):
    payload = {
        "candidate_name": "Quick Candidate",
        "job_title": "Python Engineer",
        "resume_text": "Python and FastAPI developer with experience in PostgreSQL.",
        "job_description": "We need someone with Python, FastAPI, Docker, and Kubernetes."
    }
    res = client.post("/api/analyze/quick", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert "Python" in data["matching_skills"]
    assert "Docker" in data["missing_skills"]
    assert data["overall_score"] > 0
