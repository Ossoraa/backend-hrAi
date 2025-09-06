from sqlalchemy import Column, Integer, String, Enum
from database import Base
from enum import Enum as PyEnum

class UserRole(str, PyEnum):
    applicant = "applicant"
    employer = "employer"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)  # Это email для логина
    contact_email = Column(String)  # Дополнительный email для уведомлений
    hashed_password = Column(String)
    role = Column(Enum(UserRole), default=UserRole.applicant)