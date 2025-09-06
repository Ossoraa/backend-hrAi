import os
from dotenv import load_dotenv
import yagmail
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

def test_email_configuration():
    """Проверка конфигурации email"""
    print("=== Проверка конфигурации email ===")
    email_address = os.getenv("EMAIL_ADDRESS")
    email_password = os.getenv("EMAIL_PASSWORD")
    email_host = os.getenv("EMAIL_HOST", "smtp.gmail.com")
    email_port = os.getenv("EMAIL_PORT", "587")

    print(f"EMAIL_ADDRESS: {email_address or 'Не задан'}")
    print(f"EMAIL_HOST: {email_host}")
    print(f"EMAIL_PORT: {email_port}")

    if not email_address or not email_password:
        print("❌ Не указаны EMAIL_ADDRESS или EMAIL_PASSWORD")
        return

    try:
        print("Попытка подключения к SMTP серверу...")
        yag = yagmail.SMTP(
            email_address,
            email_password,
            host=email_host,
            port=int(email_port)
        )
        print("✅ Подключение к SMTP серверу успешно")

        # Тестовая отправка
        print("Отправка тестового письма...")
        yag.send(
            to=email_address,
            subject="Тестовое письмо",
            contents="Если вы получили это письмо, значит настройка email успешна!"
        )
        print("✅ Тестовое письмо отправлено успешно")

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        error_str = str(e).lower()
        if "authentication" in error_str or "username and password not accepted" in error_str:
            print("\n🔧 РЕКОМЕНДАЦИИ ПО ИСПРАВЛЕНИЮ:")
            print("1. Для Gmail используйте ПАРОЛЬ ПРИЛОЖЕНИЯ, а не обычный пароль")
            print("2. Включите двухфакторную аутентификацию в Google аккаунте")
            print("3. Создайте пароль приложения: Google Account → Security → 2-Step Verification → App passwords")
            print("4. Выберите Mail и скопируйте 16-значный пароль")

if __name__ == "__main__":
    test_email_configuration()