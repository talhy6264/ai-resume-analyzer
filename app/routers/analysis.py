import json
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.resume import Resume
from app.models.job import JobDescription
from app.models.report import AnalysisReport
from app.schemas.report import (
    AnalyzeRequest,
    QuickAnalyzeRequest,
    AnalysisReportResponse,
)
from app.services.parser import resume_parser
from app.services.analyzer import resume_analyzer
from app.services.ai_service import ai_service
from app.services.skill_extractor import skill_extractor

router = APIRouter(prefix="/api/analyze", tags=["Analysis"])


@router.post("/quick", response_model=AnalysisReportResponse)
def quick_analyze(request: QuickAnalyzeRequest):
    """Perform instant analysis on raw resume and job text without persisting to database."""
    if not request.resume_text.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Resume text cannot be empty."
        )

    if not request.job_description.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job description cannot be empty."
        )

    # Parse and extract resume features
    email = resume_parser.extract_email(request.resume_text)
    candidate_name = request.candidate_name or resume_parser.extract_candidate_name(request.resume_text, email)
    skills = skill_extractor.extract_skills(request.resume_text)
    sections = resume_parser.segment_sections(request.resume_text)

    resume_data = {
        "raw_text": request.resume_text,
        "candidate_name": candidate_name,
        "email": email,
        "phone": resume_parser.extract_phone(request.resume_text),
        "linkedin": resume_parser.extract_linkedin(request.resume_text),
        "github": resume_parser.extract_github(request.resume_text),
        "skills": skills,
        "sections": sections
    }

    # Run analysis
    analysis_res = resume_analyzer.analyze(
        resume_data=resume_data,
        job_title=request.job_title or "Target Position",
        job_description=request.job_description
    )

    # Enhance with AI narrative / executive critique
    analysis_res = ai_service.generate_narrative(
        analysis_result=analysis_res,
        resume_text=request.resume_text,
        job_text=request.job_description
    )

    return AnalysisReportResponse(**analysis_res)


@router.post("/", response_model=AnalysisReportResponse, status_code=status.HTTP_201_CREATED)
def analyze_resume(
    req: AnalyzeRequest,
    db: Session = Depends(get_db)
):
    """Analyze a saved resume against a saved job description or custom job text, and save the report."""
    resume = db.query(Resume).filter(Resume.id == req.resume_id).first()
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Resume with ID {req.resume_id} not found."
        )

    job_title = "Target Position"
    job_description = ""
    required_skills = []
    job_id = None

    if req.job_id:
        job = db.query(JobDescription).filter(JobDescription.id == req.job_id).first()
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job with ID {req.job_id} not found."
            )
        job_id = job.id
        job_title = job.title
        job_description = job.description
        required_skills = job.required_skills
    elif req.custom_job_text:
        job_description = req.custom_job_text.strip()
        job_title = req.custom_job_title or "Custom Job Description"
        required_skills = skill_extractor.extract_skills(job_description)
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either job_id or custom_job_text must be provided."
        )

    sections = resume_parser.segment_sections(resume.raw_text)
    resume_data = {
        "raw_text": resume.raw_text,
        "candidate_name": resume.candidate_name,
        "email": resume.email,
        "phone": resume.phone,
        "linkedin": resume.linkedin,
        "github": resume.github,
        "skills": resume.skills,
        "sections": sections
    }

    # Run analysis
    analysis_res = resume_analyzer.analyze(
        resume_data=resume_data,
        job_title=job_title,
        job_description=job_description,
        required_skills=required_skills
    )

    # Generate AI Narrative
    analysis_res = ai_service.generate_narrative(
        analysis_result=analysis_res,
        resume_text=resume.raw_text,
        job_text=job_description
    )

    # Persist report to database
    report = AnalysisReport(
        resume_id=resume.id,
        job_id=job_id,
        candidate_name=resume.candidate_name,
        job_title=job_title,
        overall_score=analysis_res["overall_score"],
        skills_match_score=analysis_res["skills_match_score"],
        experience_score=analysis_res["experience_score"],
        formatting_score=analysis_res["formatting_score"],
        action_verb_score=analysis_res["action_verb_score"],
        matching_skills_json=json.dumps(analysis_res["matching_skills"]),
        missing_skills_json=json.dumps(analysis_res["missing_skills"]),
        strengths_json=json.dumps(analysis_res["strengths"]),
        weaknesses_json=json.dumps(analysis_res["weaknesses"]),
        suggestions_json=json.dumps(analysis_res["suggestions"]),
        bullet_improvements_json=json.dumps(analysis_res["bullet_improvements"]),
        ai_summary=analysis_res.get("ai_summary"),
        analysis_mode=analysis_res.get("analysis_mode", "hybrid_nlp")
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    # Prepare response
    res_dict = {
        "id": report.id,
        "resume_id": report.resume_id,
        "job_id": report.job_id,
        "candidate_name": report.candidate_name,
        "job_title": report.job_title,
        "overall_score": report.overall_score,
        "skills_match_score": report.skills_match_score,
        "experience_score": report.experience_score,
        "formatting_score": report.formatting_score,
        "action_verb_score": report.action_verb_score,
        "matching_skills": report.matching_skills,
        "missing_skills": report.missing_skills,
        "strengths": report.strengths,
        "weaknesses": report.weaknesses,
        "suggestions": report.suggestions,
        "bullet_improvements": report.bullet_improvements,
        "ai_summary": report.ai_summary,
        "analysis_mode": report.analysis_mode,
        "created_at": report.created_at
    }

    return AnalysisReportResponse(**res_dict)


# Reports router
reports_router = APIRouter(prefix="/api/reports", tags=["Reports"])


@reports_router.get("/", response_model=List[AnalysisReportResponse])
def list_reports(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """List all saved analysis reports."""
    reports = db.query(AnalysisReport).order_by(AnalysisReport.created_at.desc()).offset(skip).limit(limit).all()
    results = []
    for rep in reports:
        results.append(AnalysisReportResponse(
            id=rep.id,
            resume_id=rep.resume_id,
            job_id=rep.job_id,
            candidate_name=rep.candidate_name,
            job_title=rep.job_title,
            overall_score=rep.overall_score,
            skills_match_score=rep.skills_match_score,
            experience_score=rep.experience_score,
            formatting_score=rep.formatting_score,
            action_verb_score=rep.action_verb_score,
            matching_skills=rep.matching_skills,
            missing_skills=rep.missing_skills,
            strengths=rep.strengths,
            weaknesses=rep.weaknesses,
            suggestions=rep.suggestions,
            bullet_improvements=rep.bullet_improvements,
            ai_summary=rep.ai_summary,
            analysis_mode=rep.analysis_mode,
            created_at=rep.created_at
        ))
    return results


@reports_router.get("/{report_id}", response_model=AnalysisReportResponse)
def get_report(
    report_id: int,
    db: Session = Depends(get_db)
):
    """Retrieve full details of a saved analysis report."""
    rep = db.query(AnalysisReport).filter(AnalysisReport.id == report_id).first()
    if not rep:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis report with ID {report_id} not found."
        )

    return AnalysisReportResponse(
        id=rep.id,
        resume_id=rep.resume_id,
        job_id=rep.job_id,
        candidate_name=rep.candidate_name,
        job_title=rep.job_title,
        overall_score=rep.overall_score,
        skills_match_score=rep.skills_match_score,
        experience_score=rep.experience_score,
        formatting_score=rep.formatting_score,
        action_verb_score=rep.action_verb_score,
        matching_skills=rep.matching_skills,
        missing_skills=rep.missing_skills,
        strengths=rep.strengths,
        weaknesses=rep.weaknesses,
        suggestions=rep.suggestions,
        bullet_improvements=rep.bullet_improvements,
        ai_summary=rep.ai_summary,
        analysis_mode=rep.analysis_mode,
        created_at=rep.created_at
    )


@reports_router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_report(
    report_id: int,
    db: Session = Depends(get_db)
):
    """Delete a saved report."""
    rep = db.query(AnalysisReport).filter(AnalysisReport.id == report_id).first()
    if not rep:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis report with ID {report_id} not found."
        )

    db.delete(rep)
    db.commit()
    return None
