import sys
import os
from dotenv import load_dotenv

# Добавляем путь к app директории
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Загружаем переменные окружения
load_dotenv()

from services.ai_services import ai_service

def test_ai_service_initialization():
    """Проверка инициализации AI сервиса"""
    print("=== Тест инициализации AI сервиса ===")
    print(f"AI сервис включен: {ai_service.client is not None}")
    print(f"Используемая модель: {getattr(ai_service, 'model', 'Не определена')}")

    if ai_service.client is None:
        print("❌ AI сервис не инициализирован")
        return False
    else:
        print("✅ AI сервис инициализирован успешно")
        return True

def test_resume_evaluation():
    """Тест оценки резюме"""
    print("\n=== Тест оценки соответствия кандидата ===")

    # Тестовые данные
    test_resume = """
    Иван Иванов
    Python Developer

    Опыт работы:
    - Senior Python Developer, TechCorp (3 года)
    - Skills: Python, FastAPI, Django, PostgreSQL, Docker
    - Участие в разработке микросервисной архитектуры
    - Оптимизация баз данных, улучшение производительности на 40%

    Образование:
    - МГТУ, Инженер программного обеспечения
    """

    test_vacancy = """
    Требуется Python Developer

    Обязанности:
    - Разработка и поддержка backend сервисов
    - Работа с FastAPI и PostgreSQL
    - Docker контейнеризация
    - Участие в code review

    Требования:
    - Опыт работы с Python 3+ лет
    - Знание FastAPI/Django
    - Опыт работы с PostgreSQL
    - Понимание Docker
    """

    try:
        result = ai_service.evaluate_candidate_match(test_resume, test_vacancy)

        print("✅ Оценка выполнена успешно")
        print(f"Процент соответствия: {result.get('match_percentage', 'Не определен')}%")
        print(f"Общая оценка: {result.get('overall_assessment', 'Не определена')}")
        print(f"Сильные стороны: {len(result.get('strengths', []))}")
        print(f"Слабые стороны: {len(result.get('weaknesses', []))}")
        print(f"Рекомендации: {len(result.get('recommendations', []))}")

        # Выводим детали
        print("\nДетали анализа:")
        if result.get('strengths'):
            print("Сильные стороны:")
            for strength in result['strengths'][:3]:  # Показываем первые 3
                print(f"  • {strength}")

        if result.get('recommendations'):
            print("Рекомендации:")
            for rec in result['recommendations'][:3]:  # Показываем первые 3
                print(f"  • {rec}")

        return True

    except Exception as e:
        print(f"❌ Ошибка при оценке: {e}")
        return False

def test_low_match_scenario():
    """Тест сценария низкого соответствия"""
    print("\n=== Тест сценария низкого соответствия ===")

    test_resume = """
    Мария Петрова
    Дизайнер интерьеров

    Опыт работы:
    - Дизайнер, StudioDesign (5 лет)
    - Работа с 3D визуализацией
    - Подбор материалов и мебели
    """

    test_vacancy = """
    Требуется Java Senior Developer

    Обязанности:
    - Разработка enterprise приложений
    - Архитектурные решения

    Требования:
    - Java 8+, Spring Framework
    - Опыт работы 5+ лет
    - Microservices, Docker, Kubernetes
    """

    try:
        result = ai_service.evaluate_candidate_match(test_resume, test_vacancy)

        print("✅ Оценка выполнена успешно")
        match_percentage = result.get('match_percentage', 0)
        print(f"Процент соответствия: {match_percentage}%")

        if match_percentage < 50:
            print("✅ Корректно определено низкое соответствие")
        else:
            print("⚠️  Неожиданно высокий процент соответствия")

        return True

    except Exception as e:
        print(f"❌ Ошибка при оценке: {e}")
        return False

def test_edge_cases():
    """Тест пограничных случаев"""
    print("\n=== Тест пограничных случаев ===")

    # Пустое резюме
    try:
        result = ai_service.evaluate_candidate_match("", "Тестовая вакансия")
        print("✅ Обработка пустого резюме: OK")
    except Exception as e:
        print(f"❌ Ошибка при пустом резюме: {e}")

    # Пустая вакансия
    try:
        result = ai_service.evaluate_candidate_match("Тестовое резюме", "")
        print("✅ Обработка пустой вакансии: OK")
    except Exception as e:
        print(f"❌ Ошибка при пустой вакансии: {e}")

    # Очень короткие тексты
    try:
        result = ai_service.evaluate_candidate_match("Python", "Python developer needed")
        print("✅ Обработка коротких текстов: OK")
    except Exception as e:
        print(f"❌ Ошибка при коротких текстах: {e}")

def main():
    """Основная функция тестирования"""
    print("🚀 Запуск тестов AI сервиса")
    print("=" * 50)

    # Проверяем конфигурацию
    if not os.getenv("OPENROUTER_API_KEY"):
        print("❌ Не найден OPENROUTER_API_KEY в .env файле")
        print("Пожалуйста, добавьте API ключ в файл .env")
        return

    tests_passed = 0
    total_tests = 4

    # Запускаем тесты
    if test_ai_service_initialization():
        tests_passed += 1

    if test_resume_evaluation():
        tests_passed += 1

    if test_low_match_scenario():
        tests_passed += 1

    test_edge_cases()  # Этот тест не влияет на счетчик

    print("\n" + "=" * 50)
    print(f"Результаты тестирования: {tests_passed}/{total_tests} тестов пройдено")

    if tests_passed == total_tests:
        print("🎉 Все основные тесты AI сервиса пройдены успешно!")
        print("✅ Система готова к работе")
    else:
        print("⚠️  Некоторые тесты не пройдены. Проверьте конфигурацию.")

if __name__ == "__main__":
    main()