from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    experience = Column(Text)
    skills = Column(Text)
    file_path = Column(String)  # путь к файлу
    file_type = Column(String)  # pdf, docx
    extracted_text = Column(Text)  # извлеченный текст из файла
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    applicant_id = Column(Integer, ForeignKey("users.id"))

    applicant = relationship("User")
