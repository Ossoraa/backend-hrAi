from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import json

class ApplicationBase(BaseModel):
    cover_letter: Optional[str] = None

class ApplicationCreate(ApplicationBase):
    resume_id: int

class ApplicationResponse(ApplicationBase):
    id: int
    applied_at: datetime
    match_percentage: Optional[float] = None
    ai_analysis: Optional[dict] = None
    resume_id: int
    vacancy_id: int
    applicant_id: int

    class Config:
        from_attributes = True
        json_encoders = {
            dict: lambda v: v if isinstance(v, dict) else json.loads(v) if isinstance(v, str) else {}
        }