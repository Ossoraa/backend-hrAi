import os
import uuid
from typing import Optional
from PyPDF2 import PdfReader
from docx import Document

UPLOAD_DIR = "app/uploads/resumes"


def save_uploaded_file(file_content: bytes, filename: str) -> str:
    """Сохраняет загруженный файл и возвращает путь к нему"""
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)

    # Генерируем уникальное имя файла
    unique_filename = f"{uuid.uuid4()}_{filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as f:
        f.write(file_content)

    return file_path


def extract_text_from_pdf(file_path: str) -> str:
    """Извлекает текст из PDF файла"""
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        return f"Ошибка извлечения текста из PDF: {str(e)}"


def extract_text_from_docx(file_path: str) -> str:
    """Извлекает текст из DOCX файла"""
    try:
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text.strip()
    except Exception as e:
        return f"Ошибка извлечения текста из DOCX: {str(e)}"


def extract_text_from_file(file_path: str, file_type: str) -> str:
    """Извлекает текст из файла в зависимости от типа"""
    if file_type == "pdf":
        return extract_text_from_pdf(file_path)
    elif file_type == "docx":
        return extract_text_from_docx(file_path)
    else:
        return "Неподдерживаемый формат файла"
