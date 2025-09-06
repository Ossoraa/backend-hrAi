import os
import yagmail
from typing import Dict
from dotenv import load_dotenv
import logging

load_dotenv()

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailService:
    def __init__(self):
        self.email_address = os.getenv("EMAIL_ADDRESS")
        self.email_password = os.getenv("EMAIL_PASSWORD")
        self.email_host = os.getenv("EMAIL_HOST", "smtp.gmail.com")
        self.email_port = int(os.getenv("EMAIL_PORT", "587"))

        if self.email_address and self.email_password:
            try:
                self.yag = yagmail.SMTP(
                    self.email_address,
                    self.email_password,
                    host=self.email_host,
                    port=self.email_port
                )
                self.enabled = True
                logger.info("Email сервис инициализирован успешно")
            except Exception as e:
                logger.error(f"Ошибка инициализации email сервиса: {e}")
                self.enabled = False
        else:
            self.enabled = False
            logger.warning("Email сервис отключен: не указаны учетные данные")

    def send_rejection_email(self, to_email: str, vacancy_title: str, ai_analysis: Dict):
        """
        Отправляет email с отказом кандидату
        """
        if not self.enabled:
            logger.warning("Email сервис отключен")
            return False

        try:
            subject = f"Результат подачи заявки на вакансию: {vacancy_title}"

            body = [
                f"Здравствуйте!",
                f"",
                f"Благодарим вас за интерес к вакансии '{vacancy_title}'.",
                f"",
                f"К сожалению, после автоматической оценки вашего резюме мы пришли к выводу, что на данный момент вы не совсем подходите для этой позиции.",
                f"",
                f"Процент соответствия: {ai_analysis.get('match_percentage', 0)}%",
                f"",
                f"Рекомендации по улучшению:",
            ]

            recommendations = ai_analysis.get('recommendations', [])
            if recommendations:
                for rec in recommendations:
                    body.append(f"• {rec}")
            else:
                body.append("• Рекомендуем уточнить детали опыта работы")

            body.extend([
                f"",
                f"Мы сохраним ваше резюме в нашей базе и свяжемся с вами при появлении более подходящих вакансий.",
                f"",
                f"С уважением,",
                f"Команда HR"
            ])

            self.yag.send(
                to=to_email,
                subject=subject,
                contents='\n'.join(body)
            )

            logger.info(f"Email отправлен на {to_email}")
            return True

        except yagmail.YagInvalidEmailAddress as e:
            logger.error(f"Неверный email адрес: {e}")
            return False
        except Exception as e:
            logger.error(f"Ошибка отправки email: {e}")
            # Проверяем конкретные типы ошибок
            error_str = str(e).lower()
            if "authentication" in error_str or "username and password not accepted" in error_str:
                logger.error("Ошибка аутентификации. Проверьте EMAIL_ADDRESS и EMAIL_PASSWORD в .env файле")
                logger.error("Для Gmail используйте пароль приложения, а не обычный пароль")
            return False

# Глобальный экземпляр сервиса
email_service = EmailService()