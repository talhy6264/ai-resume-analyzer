import json
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, Float, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class AnalysisReport(Base):
    __tablename__ = "analysis_reports"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=True)
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="SET NULL"), nullable=True)

    # Candidate and Job metadata cache
    candidate_name = Column(String(255), nullable=True)
    job_title = Column(String(255), nullable=True)

    # Quantitative Scores (0 - 100)
    overall_score = Column(Float, nullable=False, default=0.0)
    skills_match_score = Column(Float, nullable=False, default=0.0)
    experience_score = Column(Float, nullable=False, default=0.0)
    formatting_score = Column(Float, nullable=False, default=0.0)
    action_verb_score = Column(Float, nullable=False, default=0.0)

    # Detailed Analysis Data in JSON
    matching_skills_json = Column(Text, default="[]")
    missing_skills_json = Column(Text, default="[]")
    strengths_json = Column(Text, default="[]")
    weaknesses_json = Column(Text, default="[]")
    suggestions_json = Column(Text, default="[]")
    bullet_improvements_json = Column(Text, default="[]")

    # Executive AI Narrative Summary
    ai_summary = Column(Text, nullable=True)
    analysis_mode = Column(String(50), default="hybrid_nlp")  # "gemini_ai" or "hybrid_nlp"

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    resume = relationship("Resume", backref="reports")
    job = relationship("JobDescription", backref="reports")

    # Property helpers
    @property
    def matching_skills(self):
        try:
            return json.loads(self.matching_skills_json) if self.matching_skills_json else []
        except Exception:
            return []

    @property
    def missing_skills(self):
        try:
            return json.loads(self.missing_skills_json) if self.missing_skills_json else []
        except Exception:
            return []

    @property
    def strengths(self):
        try:
            return json.loads(self.strengths_json) if self.strengths_json else []
        except Exception:
            return []

    @property
    def weaknesses(self):
        try:
            return json.loads(self.weaknesses_json) if self.weaknesses_json else []
        except Exception:
            return []

    @property
    def suggestions(self):
        try:
            return json.loads(self.suggestions_json) if self.suggestions_json else []
        except Exception:
            return []

    @property
    def bullet_improvements(self):
        try:
            return json.loads(self.bullet_improvements_json) if self.bullet_improvements_json else []
        except Exception:
            return []
