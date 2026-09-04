import os
import shutil
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.config import settings
from app.models.resume import Resume
from app.schemas.resume import ResumeResponse, ResumeListResponse, ResumeCreate
from app.services.parser import resume_parser
from app.services.skill_extractor import skill_extractor

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])


@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload and automatically parse a PDF, DOCX, or TXT resume."""
    filename = file.filename
    ext = filename.lower().split('.')[-1]
    if ext not in ["pdf", "docx", "doc", "txt", "md"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file extension '.{ext}'. Supported formats are: PDF, DOCX, TXT."
        )

    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded file is empty."
        )

    if len(file_bytes) > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB."
        )

    # Save physical file to uploads directory
    safe_filename = f"{os.urandom(4).hex()}_{filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
    with open(file_path, "wb") as f:
        f.write(file_bytes)

    # Parse resume
    try:
        parsed_data = resume_parser.parse(file_bytes, filename)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to parse resume content: {str(e)}"
        )

    db_resume = Resume(
        filename=filename,
        file_path=file_path,
        file_type=parsed_data["file_type"],
        candidate_name=parsed_data.get("candidate_name"),
        email=parsed_data.get("email"),
        phone=parsed_data.get("phone"),
        linkedin=parsed_data.get("linkedin"),
        github=parsed_data.get("github"),
        skills=parsed_data.get("skills", []),
        experience_summary=parsed_data.get("experience_summary"),
        education_summary=parsed_data.get("education_summary"),
        raw_text=parsed_data.get("raw_text", ""),
        word_count=parsed_data.get("word_count", 0)
    )

    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)

    return db_resume


@router.post("/manual", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
def create_manual_resume(
    resume_in: ResumeCreate,
    db: Session = Depends(get_db)
):
    """Create a resume entry from raw text directly."""
    if not resume_in.raw_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Resume raw text cannot be empty."
        )

    # If skills not supplied, extract them automatically
    skills = resume_in.skills or skill_extractor.extract_skills(resume_in.raw_text)
    word_count = len(resume_in.raw_text.split())

    db_resume = Resume(
        filename=resume_in.filename or "manual_entry.txt",
        file_path=None,
        file_type=resume_in.file_type or "txt",
        candidate_name=resume_in.candidate_name or resume_parser.extract_candidate_name(resume_in.raw_text, resume_in.email),
        email=resume_in.email or resume_parser.extract_email(resume_in.raw_text),
        phone=resume_in.phone or resume_parser.extract_phone(resume_in.raw_text),
        linkedin=resume_in.linkedin or resume_parser.extract_linkedin(resume_in.raw_text),
        github=resume_in.github or resume_parser.extract_github(resume_in.raw_text),
        skills=skills,
        experience_summary=resume_in.experience_summary,
        education_summary=resume_in.education_summary,
        raw_text=resume_in.raw_text,
        word_count=word_count
    )

    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)

    return db_resume


@router.get("/", response_model=List[ResumeListResponse])
def list_resumes(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List all parsed resumes."""
    resumes = db.query(Resume).order_by(Resume.created_at.desc()).offset(skip).limit(limit).all()
    results = []
    for r in resumes:
        results.append(ResumeListResponse(
            id=r.id,
            filename=r.filename,
            file_type=r.file_type,
            candidate_name=r.candidate_name,
            email=r.email,
            skills_count=len(r.skills),
            created_at=r.created_at
        ))
    return results


@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db)
):
    """Retrieve full details of a parsed resume."""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resume with ID {resume_id} not found."
        )
    return resume


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db)
):
    """Delete a resume and associated reports."""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resume with ID {resume_id} not found."
        )

    # Delete physical file if exists
    if resume.file_path and os.path.exists(resume.file_path):
        try:
            os.remove(resume.file_path)
        except Exception:
            pass

    db.delete(resume)
    db.commit()
    return None
