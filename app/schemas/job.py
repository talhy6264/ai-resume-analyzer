from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
from datetime import datetime


class JobBase(BaseModel):
    title: str
    company: Optional[str] = "Target Company"
    department: Optional[str] = None
    experience_level: Optional[str] = "Mid-Senior"
    description: str
    required_skills: List[str] = Field(default_factory=list)


class JobCreate(JobBase):
    pass


class JobResponse(JobBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
