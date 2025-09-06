from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ResumeBase(BaseModel):
    title: str
    experience: Optional[str] = None
    skills: Optional[str] = None


class ResumeCreate(ResumeBase):
    pass


class ResumeUpdate(ResumeBase):
    pass


class ResumeResponse(ResumeBase):
    id: int
    file_path: str
    file_type: str
    extracted_text: Optional[str] = None
    uploaded_at: datetime
    applicant_id: int

    class Config:
        from_attributes = True
