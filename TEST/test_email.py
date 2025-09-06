import os
from dotenv import load_dotenv
from services.email_sevices import email_service

load_dotenv()

def test_email_configuration():
    """Проверка конфигурации email"""
    print("=== Проверка конфигурации email ===")
    print(f"EMAIL_ADDRESS: {os.getenv('EMAIL_ADDRESS', 'Не задан')}")
    print(f"EMAIL_HOST: {os.getenv('EMAIL_HOST', 'smtp.gmail.com')}")
    print(f"EMAIL_PORT: {os.getenv('EMAIL_PORT', '587')}")
    print(f"Email сервис включен: {email_service.enabled}")

    if not email_service.enabled:
        print("❌ Сервис отключен. Проверьте .env файл")
        return

    # Простой тест отправки
    try:
        # Попробуем отправить тестовое письмо самому себе
        test_email = os.getenv("EMAIL_ADDRESS")
        if test_email:
            success = email_service.yag.send(
                to=test_email,
                subject="Тестовое письмо",
                contents="Если вы получили это письмо, значит настройка email успешна!"
            )
            print("✅ Тестовое письмо отправлено успешно")
        else:
            print("❌ Не указан EMAIL_ADDRESS для теста")
    except Exception as e:
        print(f"❌ Ошибка тестовой отправки: {e}")
        print("Проверьте:")
        print("1. Правильность EMAIL_ADDRESS и EMAIL_PASSWORD")
        print("2. Для Gmail используйте пароль приложения")
        print("3. Включена ли двухфакторная аутентификация")

if __name__ == "__main__":
    test_email_configuration()