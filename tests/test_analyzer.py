import pytest
from app.services.analyzer import resume_analyzer


def test_resume_analyzer_matching_and_scores():
    resume_data = {
        "candidate_name": "Alice Smith",
        "email": "alice@smith.dev",
        "phone": "+1 555-123-4567",
        "linkedin": "linkedin.com/in/alicesmith",
        "github": "github.com/alicesmith",
        "skills": ["Python", "FastAPI", "Docker", "PostgreSQL", "React", "Git"],
        "sections": {
            "experience": "5 years of engineering experience.",
            "skills": "Python, FastAPI, Docker",
            "education": "BS in CS"
        },
        "raw_text": """
        Alice Smith
        alice@smith.dev | +1 555-123-4567 | linkedin.com/in/alicesmith | github.com/alicesmith
        
        EXPERIENCE
        Senior Engineer at ACME (2020-Present)
        - Spearheaded backend migration using FastAPI and PostgreSQL, improving throughput by 40%.
        - Engineered CI/CD workflows and automated testing suites.
        - Mentored junior engineers and led agile team sprint cycles.
        
        SKILLS
        Python, FastAPI, Docker, PostgreSQL, React, Git
        
        EDUCATION
        BS in Computer Science
        """
    }

    job_title = "Senior Python Developer"
    job_description = "We need a Senior Python Developer with experience in Python, FastAPI, Docker, PostgreSQL, and Kubernetes."
    required_skills = ["Python", "FastAPI", "Docker", "PostgreSQL", "Kubernetes"]

    result = resume_analyzer.analyze(
        resume_data=resume_data,
        job_title=job_title,
        job_description=job_description,
        required_skills=required_skills
    )

    assert result["overall_score"] > 60.0
    assert result["skills_match_score"] == 80.0  # 4 out of 5 skills matched
    assert "Kubernetes" in result["missing_skills"]
    assert "FastAPI" in result["matching_skills"]
    assert "Python" in result["matching_skills"]
    assert len(result["strengths"]) > 0
    assert len(result["bullet_improvements"]) > 0
