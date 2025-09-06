from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import SessionLocal
from models.vacancy import Vacancy
from models.user import UserRole
from schemas.vacancy import VacancyCreate, VacancyResponse
from auth.auth import get_current_user

router = APIRouter(prefix="/vacancies", tags=["vacancies"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=VacancyResponse)
def create_vacancy(
    vacancy: VacancyCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role != UserRole.employer:
        raise HTTPException(
            status_code=403, detail="Only employers can create vacancies"
        )

    db_vacancy = Vacancy(**vacancy.dict(), employer_id=current_user.id)
    db.add(db_vacancy)
    db.commit()
    db.refresh(db_vacancy)
    return db_vacancy


@router.get("/", response_model=List[VacancyResponse])
def get_vacancies(db: Session = Depends(get_db)):
    return db.query(Vacancy).all()
