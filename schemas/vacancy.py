from pydantic import BaseModel
from typing import Optional


class VacancyBase(BaseModel):
    title: str
    description: str
    salary: Optional[str] = None
    company: str


class VacancyCreate(VacancyBase):
    pass


class VacancyResponse(VacancyBase):
    id: int
    employer_id: int

    class Config:
        from_attributes = True
