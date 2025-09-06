from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import SessionLocal
from models.application import Application
from models.resume import Resume
from models.vacancy import Vacancy
from models.user import UserRole, User
from schemas.application import ApplicationCreate, ApplicationResponse
from auth.auth import get_current_user
from services.ai_services import ai_service
from services.email_sevices import email_service
import json
import logging

router = APIRouter(prefix="/applications", tags=["applications"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/", response_model=ApplicationResponse)
def apply_for_vacancy(
    application: ApplicationCreate,
    vacancy_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # Проверяем роль пользователя
    if current_user.role != UserRole.applicant:
        raise HTTPException(status_code=403, detail="Only applicants can apply for vacancies")

    # Проверяем существование вакансии
    vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
    if not vacancy:
        raise HTTPException(status_code=404, detail="Vacancy not found")

    # Проверяем существование резюме
    resume = db.query(Resume).filter(Resume.id == application.resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Проверяем, что резюме принадлежит пользователю
    if resume.applicant_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only apply with your own resume")

    # Проверяем, не подавал ли уже отклик
    existing_application = db.query(Application).filter(
        Application.vacancy_id == vacancy_id,
        Application.applicant_id == current_user.id
    ).first()

    if existing_application:
        raise HTTPException(status_code=400, detail="You have already applied for this vacancy")

    # Получаем полную информацию о пользователе для email
    applicant = db.query(User).filter(User.id == current_user.id).first()

    # Анализируем соответствие с помощью ИИ
    ai_analysis = ai_service.evaluate_candidate_match(
        resume.extracted_text or "",
        vacancy.description or ""
    )

    # Создаем отклик
    db_application = Application(
        cover_letter=application.cover_letter,
        resume_id=application.resume_id,
        vacancy_id=vacancy_id,
        applicant_id=current_user.id,
        match_percentage=ai_analysis.get("match_percentage", 0),
        ai_analysis=json.dumps(ai_analysis, ensure_ascii=False)
    )

    db.add(db_application)
    db.commit()
    db.refresh(db_application)

    # Отправляем уведомление по email
    try:
        contact_email = applicant.contact_email or applicant.email

        if db_application.match_percentage < 50:
            # Отправляем email с отказом
            email_service.send_rejection_email(
                to_email=contact_email,
                vacancy_title=vacancy.title,
                ai_analysis=ai_analysis
            )
        else:
            # Отправляем положительный email
            email_service.send_acceptance_email(
                to_email=contact_email,
                vacancy_title=vacancy.title,
                ai_analysis=ai_analysis
            )
    except Exception as e:
        logging.error(f"Ошибка отправки email уведомления: {e}")

    return db_application

@router.get("/vacancy/{vacancy_id}", response_model=List[ApplicationResponse])
def get_vacancy_applications(
    vacancy_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    # Проверяем, что пользователь - работодатель этой вакансии
    vacancy = db.query(Vacancy).filter(Vacancy.id == vacancy_id).first()
    if not vacancy:
        raise HTTPException(status_code=404, detail="Vacancy not found")

    if vacancy.employer_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only view applications for your own vacancies")

    applications = db.query(Application).filter(Application.vacancy_id == vacancy_id).all()

    # Преобразуем JSON в словарь
    for app in applications:
        if app.ai_analysis and isinstance(app.ai_analysis, str):
            try:
                app.ai_analysis = json.loads(app.ai_analysis)
            except:
                app.ai_analysis = {}

    return applications

@router.get("/my", response_model=List[ApplicationResponse])
def get_my_applications(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    applications = db.query(Application).filter(Application.applicant_id == current_user.id).all()

    # Преобразуем JSON в словарь
    for app in applications:
        if app.ai_analysis and isinstance(app.ai_analysis, str):
            try:
                app.ai_analysis = json.loads(app.ai_analysis)
            except:
                app.ai_analysis = {}

    return applications