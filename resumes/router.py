from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
from database import SessionLocal
from models.resume import Resume
from models.user import UserRole
from schemas.resume import ResumeCreate, ResumeResponse
from auth.auth import get_current_user
from services.file_service import save_uploaded_file, extract_text_from_file

router = APIRouter(prefix="/resumes", tags=["resumes"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=ResumeResponse)
async def upload_resume(
    file: UploadFile = File(...),
    title: str = Form(...),
    experience: str = Form(None),
    skills: str = Form(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    # Проверяем роль пользователя
    if current_user.role != UserRole.applicant:
        raise HTTPException(
            status_code=403, detail="Only applicants can upload resumes"
        )

    # Проверяем тип файла
    allowed_types = [
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400, detail="Only PDF and DOCX files are allowed"
        )

    # Определяем тип файла
    file_type = "pdf" if file.content_type == "application/pdf" else "docx"

    # Читаем содержимое файла
    file_content = await file.read()

    # Сохраняем файл
    file_path = save_uploaded_file(file_content, file.filename)

    # Извлекаем текст из файла
    extracted_text = extract_text_from_file(file_path, file_type)

    # Создаем запись в БД
    db_resume = Resume(
        title=title,
        experience=experience,
        skills=skills,
        file_path=file_path,
        file_type=file_type,
        extracted_text=extracted_text,
        applicant_id=current_user.id,
    )

    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)

    return db_resume


@router.get("/", response_model=List[ResumeResponse])
def get_my_resumes(
    db: Session = Depends(get_db), current_user=Depends(get_current_user)
):
    return db.query(Resume).filter(Resume.applicant_id == current_user.id).all()


@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Проверяем права доступа
    if (
        resume.applicant_id != current_user.id
        and current_user.role != UserRole.employer
    ):
        raise HTTPException(status_code=403, detail="Not enough permissions")

    return resume
