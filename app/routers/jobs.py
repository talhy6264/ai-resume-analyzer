from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.job import JobDescription
from app.schemas.job import JobCreate, JobResponse
from app.services.skill_extractor import skill_extractor

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.post("/", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(
    job_in: JobCreate,
    db: Session = Depends(get_db)
):
    """Create a target Job Description with automatic skill detection."""
    if not job_in.description.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job description text cannot be empty."
        )

    # Automatically extract required skills if none or few provided
    skills = job_in.required_skills
    if not skills:
        skills = skill_extractor.extract_skills(f"{job_in.title} {job_in.description}")

    db_job = JobDescription(
        title=job_in.title.strip(),
        company=job_in.company.strip() if job_in.company else "Target Company",
        department=job_in.department,
        experience_level=job_in.experience_level or "Mid-Senior",
        description=job_in.description.strip(),
        required_skills=skills
    )

    db.add(db_job)
    db.commit()
    db.refresh(db_job)

    return db_job


@router.get("/", response_model=List[JobResponse])
def list_jobs(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List all created job descriptions."""
    return db.query(JobDescription).order_by(JobDescription.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    """Retrieve job description details by ID."""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found."
        )
    return job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    """Delete a job description."""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job with ID {job_id} not found."
        )

    db.delete(job)
    db.commit()
    return None
