import os
from openai import OpenAI
from typing import Dict, Optional
import json

# Загрузка переменных окружения
from dotenv import load_dotenv
load_dotenv()

class AIService:
    def __init__(self):
        self.client = OpenAI(
            base_url=os.getenv("OPENROUTER_BASE_URL"),
            api_key=os.getenv("OPENROUTER_API_KEY")
        )
        self.model = "deepseek/deepseek-chat-v3.1:free"  # или другая модель

    def evaluate_candidate_match(self, resume_text: str, vacancy_description: str) -> Dict:
        """
        Оценивает соответствие кандидата вакансии
        """
        prompt = f"""
        Ты - HR-аналитик. Оцени, насколько резюме кандидата подходит для вакансии.

        ВАКАНСИЯ:
        {vacancy_description}

        РЕЗЮМЕ КАНДИДАТА:
        {resume_text}

        Ответь в формате JSON с полями:
        - match_percentage: число от 0 до 100 (процент соответствия)
        - strengths: массив строк (сильные стороны кандидата)
        - weaknesses: массив строк (слабые стороны кандидата)
        - recommendations: массив строк (рекомендации по улучшению)
        - overall_assessment: строка (общая оценка)

        Пример ответа:
        {{
            "match_percentage": 85,
            "strengths": ["Опыт работы с Python", "Знание FastAPI"],
            "weaknesses": ["Нет опыта с React"],
            "recommendations": ["Изучить React для фронтенд-разработки"],
            "overall_assessment": "Сильный кандидат с хорошим потенциалом"
        }}
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Ты профессиональный HR-аналитик"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )

            # Извлекаем JSON из ответа
            content = response.choices[0].message.content

            # Пытаемся распарсить JSON
            try:
                result = json.loads(content)
            except json.JSONDecodeError:
                # Если не удалось распарсить, создаем базовый ответ
                result = {
                    "match_percentage": 50,
                    "strengths": ["Общие навыки программирования"],
                    "weaknesses": ["Недостаточно конкретной информации"],
                    "recommendations": ["Уточнить детали опыта работы"],
                    "overall_assessment": "Требуется дополнительная информация"
                }

            return result

        except Exception as e:
            return {
                "match_percentage": 0,
                "strengths": [],
                "weaknesses": [f"Ошибка анализа: {str(e)}"],
                "recommendations": ["Повторить анализ"],
                "overall_assessment": "Ошибка при оценке соответствия"
            }

# Глобальный экземпляр сервиса
ai_service = AIService()