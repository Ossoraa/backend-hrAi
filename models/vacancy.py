from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Vacancy(Base):
    __tablename__ = "vacancies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    salary = Column(String)
    company = Column(String)
    employer_id = Column(Integer, ForeignKey("users.id"))

    employer = relationship("User")
