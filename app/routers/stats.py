from collections import Counter
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.resume import Resume
from app.models.job import JobDescription
from app.models.report import AnalysisReport
from app.schemas.report import StatsResponse

router = APIRouter(prefix="/api/stats", tags=["Statistics"])


@router.get("/", response_model=StatsResponse)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get aggregated analytics across resumes, jobs, and analysis reports."""
    total_resumes = db.query(Resume).count()
    total_jobs = db.query(JobDescription).count()
    reports = db.query(AnalysisReport).all()
    total_analyses = len(reports)

    avg_score = 0.0
    matching_counter = Counter()
    missing_counter = Counter()

    if total_analyses > 0:
        total_score = sum(r.overall_score for r in reports)
        avg_score = round(total_score / total_analyses, 1)

        for r in reports:
            for skill in r.matching_skills:
                matching_counter[skill] += 1
            for skill in r.missing_skills:
                missing_counter[skill] += 1

    top_matching = [{"skill": k, "count": v} for k, v in matching_counter.most_common(8)]
    top_missing = [{"skill": k, "count": v} for k, v in missing_counter.most_common(8)]

    return StatsResponse(
        total_resumes=total_resumes,
        total_jobs=total_jobs,
        total_analyses=total_analyses,
        average_ats_score=avg_score,
        top_matching_skills=top_matching,
        top_missing_skills=top_missing
    )
