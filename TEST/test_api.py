import requests
import json

BASE_URL = "http://localhost:8004"  # Изменил на 8000


def test_server_available():
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"✅ Сервер доступен: {response.status_code}")
        return True
    except requests.exceptions.ConnectionError:
        print("❌ Сервер недоступен. Запустите: uvicorn app.main:app --reload")
        return False


def test_registration():
    print("=== Тест регистрации (соискатель) ===")
    data = {"email": "applicant@test.com", "password": "password123", "role": "applicant"}
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            return response.json().get("access_token")
        else:
            print(f"Error: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения. Сервер не запущен?")
        return None


def test_employer_registration():
    print("\n=== Тест регистрации (работодатель) ===")
    data = {"email": "employer@test.com", "password": "password123", "role": "employer"}
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            return response.json().get("access_token")
        else:
            print(f"Error: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения. Сервер не запущен?")
        return None


def test_login(email="applicant@test.com"):
    print(f"\n=== Тест логина ({email}) ===")
    data = {"email": email, "password": "password123"}
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            return response.json().get("access_token")
        else:
            print(f"Error: {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения. Сервер не запущен?")
        return None


def test_create_vacancy(token):
    print("\n=== Тест создания вакансии ===")
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "title": "Python Developer",
        "description": "Looking for experienced Python developer with FastAPI experience",
        "salary": "100000-150000",
        "company": "Tech Corp",
    }
    try:
        response = requests.post(f"{BASE_URL}/vacancies/", headers=headers, json=data)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            return response.json().get("id")
        else:
            print(f"Error: {response.text}")
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения. Сервер не запущен?")


def test_get_vacancies():
    print("\n=== Тест получения вакансий ===")
    try:
        response = requests.get(f"{BASE_URL}/vacancies/")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения. Сервер не запущен?")


def test_upload_resume(token, resume_path=None):
    print("\n=== Тест загрузки резюме ===")
    headers = {"Authorization": f"Bearer {token}"}

    # Создаем тестовый PDF файл, если не указан путь
    if not resume_path:
        # Создаем простой тестовый файл
        test_content = "Test Resume Content\nName: John Doe\nSkills: Python, FastAPI, Vue.js"
        with open("test_resume.txt", "w") as f:
            f.write(test_content)
        resume_path = "test_resume.txt"

    try:
        with open(resume_path, "rb") as f:
            files = {"file": (resume_path.split("/")[-1], f, "application/pdf")}
            data = {
                "title": "Мое резюме",
                "experience": "3 года разработки на Python",
                "skills": "Python, FastAPI, SQL"
            }
            response = requests.post(
                f"{BASE_URL}/resumes/",
                headers=headers,
                files=files,
                data=data
            )

        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
            return response.json().get("id")
        else:
            print(f"Error: {response.text}")
    except FileNotFoundError:
        print(f"❌ Файл {resume_path} не найден")
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения. Сервер не запущен?")
    except Exception as e:
        print(f"❌ Ошибка: {e}")


def test_get_my_resumes(token):
    print("\n=== Тест получения моих резюме ===")
    headers = {"Authorization": f"Bearer {token}"}
    try:
        response = requests.get(f"{BASE_URL}/resumes/", headers=headers)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения. Сервер не запущен?")


if __name__ == "__main__":
    # Проверим доступность сервера
    if not test_server_available():
        exit(1)

    # Тест регистрации соискателя
    applicant_token = test_registration()

    # Если регистрация не удалась, пробуем логин
    if not applicant_token:
        applicant_token = test_login("applicant@test.com")

    # Тест регистрации работодателя
    employer_token = test_employer_registration()

    # Если регистрация не удалась, пробуем логин
    if not employer_token:
        employer_token = test_login("employer@test.com")

    # Тест создания вакансии (работодатель)
    if employer_token:
        vacancy_id = test_create_vacancy(employer_token)

    # Тест получения вакансий (все могут смотреть)
    test_get_vacancies()

    # Тест загрузки резюме (соискатель)
    if applicant_token:
        resume_id = test_upload_resume(applicant_token)

    # Тест получения своих резюме
    if applicant_token:
        test_get_my_resumes(applicant_token)

    print("\n🎉 Тестирование завершено!")