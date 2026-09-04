import json
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime
from app.database import Base


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=True, default="Target Company")
    department = Column(String(255), nullable=True)
    experience_level = Column(String(100), nullable=True)  # Entry, Mid, Senior, Lead
    description = Column(Text, nullable=False)

    # Extracted or specified required skills
    required_skills_json = Column(Text, default="[]")

    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    @property
    def required_skills(self):
        try:
            return json.loads(self.required_skills_json) if self.required_skills_json else []
        except Exception:
            return []

    @required_skills.setter
    def required_skills(self, value):
        self.required_skills_json = json.dumps(value if isinstance(value, list) else [])
