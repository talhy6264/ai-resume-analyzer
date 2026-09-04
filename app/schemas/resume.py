from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime


class ResumeBase(BaseModel):
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    experience_summary: Optional[str] = None
    education_summary: Optional[str] = None


class ResumeCreate(ResumeBase):
    filename: str
    file_type: str
    raw_text: str
    file_path: Optional[str] = None
    word_count: int = 0


class ResumeResponse(ResumeBase):
    id: int
    filename: str
    file_type: str
    raw_text: str
    word_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResumeListResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    skills_count: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
