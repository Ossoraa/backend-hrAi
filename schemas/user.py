from pydantic import BaseModel
from typing import Optional
from enum import Enum

class UserRole(str, Enum):
    applicant = "applicant"
    employer = "employer"

class UserBase(BaseModel):
    email: str
    contact_email: Optional[str] = None
    role: UserRole = UserRole.applicant

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None