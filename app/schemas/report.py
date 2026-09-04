from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime


class BulletImprovement(BaseModel):
    original: str
    improved: str
    impact_reason: str


class QuickAnalyzeRequest(BaseModel):
    resume_text: str
    job_description: str
    candidate_name: Optional[str] = "Candidate"
    job_title: Optional[str] = "Target Position"


class AnalyzeRequest(BaseModel):
    resume_id: int
    job_id: Optional[int] = None
    custom_job_text: Optional[str] = None
    custom_job_title: Optional[str] = None


class AnalysisReportResponse(BaseModel):
    id: Optional[int] = None
    resume_id: Optional[int] = None
    job_id: Optional[int] = None
    candidate_name: Optional[str] = None
    job_title: Optional[str] = None

    overall_score: float
    skills_match_score: float
    experience_score: float
    formatting_score: float
    action_verb_score: float

    matching_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
    bullet_improvements: List[Dict[str, Any]] = Field(default_factory=list)

    ai_summary: Optional[str] = None
    analysis_mode: str = "hybrid_nlp"
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class StatsResponse(BaseModel):
    total_resumes: int
    total_jobs: int
    total_analyses: int
    average_ats_score: float
    top_matching_skills: List[Dict[str, Any]]
    top_missing_skills: List[Dict[str, Any]]
