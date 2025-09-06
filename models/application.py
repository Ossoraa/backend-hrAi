from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    cover_letter = Column(Text)
    applied_at = Column(DateTime, default=datetime.utcnow)
    match_percentage = Column(Float)  # Процент соответствия
    ai_analysis = Column(Text)  # JSON с анализом от ИИ

    # Связи
    resume_id = Column(Integer, ForeignKey("resumes.id"))
    vacancy_id = Column(Integer, ForeignKey("vacancies.id"))
    applicant_id = Column(Integer, ForeignKey("users.id"))

    resume = relationship("Resume")
    vacancy = relationship("Vacancy")
    applicant = relationship("User")