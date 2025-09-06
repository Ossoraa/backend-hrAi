from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import Base, engine
from models import user, vacancy, resume, application
from auth import router as auth_router
from users import router as users_router
from vacansiec import router as vacancies_router
from resumes import router as resumes_router
from application import router as applications_router

# Создаем все таблицы
Base.metadata.create_all(bind=engine)

app = FastAPI(title="HH Clone API")

# Подключаем статические файлы
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Подключаем роутеры
app.include_router(auth_router.router)
app.include_router(users_router.router)
app.include_router(vacancies_router.router)
app.include_router(resumes_router.router)
app.include_router(applications_router.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to HH Clone API"}