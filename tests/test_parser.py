import pytest
from app.services.parser import resume_parser
from app.services.skill_extractor import skill_extractor


def test_skill_extractor():
    sample_text = """
    Experienced Software Engineer skilled in Python, FastAPI, Docker, Kubernetes,
    React, TypeScript, PostgreSQL, and AWS (EC2, S3). Familiar with Machine Learning and PyTorch.
    """
    skills = skill_extractor.extract_skills(sample_text)

    assert "Python" in skills
    assert "FastAPI" in skills
    assert "Docker" in skills
    assert "Kubernetes" in skills
    assert "React" in skills
    assert "TypeScript" in skills
    assert "PostgreSQL" in skills
    assert "AWS" in skills
    assert "Machine Learning" in skills
    assert "PyTorch" in skills


def test_resume_parser_txt():
    sample_txt = """
    John Developer
    San Francisco, CA | john.dev@example.com | +1 415-555-0199
    LinkedIn: linkedin.com/in/johndev | GitHub: github.com/johndev

    PROFESSIONAL SUMMARY
    Full stack developer with 5 years experience in building APIs with Python and FastAPI.

    WORK EXPERIENCE
    Software Engineer | Tech Inc | 2021 - Present
    - Developed REST APIs and microservices using FastAPI and PostgreSQL.
    - Optimized database queries, reducing response times by 35%.

    EDUCATION
    BS in Computer Science, Stanford University
    """.encode('utf-8')

    parsed = resume_parser.parse(sample_txt, "resume.txt")

    assert parsed["candidate_name"] == "John Developer"
    assert parsed["email"] == "john.dev@example.com"
    assert parsed["phone"] is not None
    assert parsed["linkedin"] == "linkedin.com/in/johndev"
    assert parsed["github"] == "github.com/johndev"
    assert "Python" in parsed["skills"]
    assert "FastAPI" in parsed["skills"]
    assert "PostgreSQL" in parsed["skills"]
    assert parsed["file_type"] == "txt"
    assert parsed["word_count"] > 20
