"""Интеграция учёта слушателей курсов с REST API CRM (учебный вариант)."""

import json
from pathlib import Path
from typing import Any

import requests


def load_config(path: str = "config.json") -> str:
    """Загрузить адрес webhook из JSON-конфигурации."""
    try:
        with Path(path).open(encoding="utf-8") as config_file:
            config = json.load(config_file)
        url = config.get("crm_webhook_url")
        if not isinstance(url, str) or not url.strip():
            raise ValueError("В конфигурации отсутствует crm_webhook_url")
        return url.rstrip("/") + "/"
    except FileNotFoundError as error:
        raise FileNotFoundError(f"Файл конфигурации не найден: {path}") from error
    except json.JSONDecodeError as error:
        raise ValueError(f"Некорректный JSON в файле {path}: {error}") from error


def call_crm_method(webhook_url: str, method: str, payload: dict[str, Any]) -> dict[str, Any] | None:
    """Выполнить POST к методу CRM и вернуть JSON-ответ либо None при ошибке."""
    url = f"{webhook_url.rstrip('/')}/{method}.json"
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as error:
        print(f"[Ошибка соединения с CRM] Метод {method}: {error}")
    except ValueError as error:
        print(f"[Ошибка ответа CRM] Метод {method}: некорректный JSON ({error})")
    return None


def register_listener_and_application(
    webhook_url: str, listener: dict[str, Any], course_request: dict[str, Any]
) -> tuple[int | None, int | None]:
    """Создать контакт слушателя, затем заявку, связанную с его ID."""
    contact_response = call_crm_method(webhook_url, "crm.contact.add", {"fields": listener})
    if not contact_response or contact_response.get("result") is None:
        return None, None
    contact_id = int(contact_response["result"])
    deal_fields = {**course_request, "CONTACT_ID": contact_id}
    deal_response = call_crm_method(webhook_url, "crm.deal.add", {"fields": deal_fields})
    if not deal_response or deal_response.get("result") is None:
        return contact_id, None
    deal_id = int(deal_response["result"])
    print(f"Создан слушатель ID={contact_id}; заявка ID={deal_id}: {course_request['TITLE']}")
    return contact_id, deal_id


def main() -> None:
    """Выполнить четыре позитивных сценария и отдельную проверку недоступности."""
    webhook_url = load_config()
    scenarios = [
        ({"NAME": "Анна", "LAST_NAME": "Соколова", "SECOND_NAME": "Игоревна", "GROUP": "Т9-ИП-25-2", "PHONE": "+7 900 111-22-33", "EMAIL": "anna@example.ru", "ROLE": "Слушатель курсов"}, {"TITLE": "Заявка: Python для начинающих — Анна Соколова", "COURSE_NAME": "Python для начинающих", "EDUCATION_FORM": "Очная", "OPPORTUNITY": 12000, "CURRENCY_ID": "RUB", "STAGE_ID": "NEW"}),
        ({"NAME": "Иван", "LAST_NAME": "Петров", "SECOND_NAME": "Алексеевич", "GROUP": "Т9-ИП-25-2", "PHONE": "+7 900 222-33-44", "EMAIL": "ivan@example.ru", "ROLE": "Слушатель курсов"}, {"TITLE": "Заявка: Основы баз данных — Иван Петров", "COURSE_NAME": "Основы баз данных", "EDUCATION_FORM": "Дистанционная", "OPPORTUNITY": 15000, "CURRENCY_ID": "RUB", "STAGE_ID": "NEW"}),
        ({"NAME": "Мария", "LAST_NAME": "Кузнецова", "SECOND_NAME": "Олеговна", "GROUP": "Т9-ИП-25-2", "PHONE": "+7 900 333-44-55", "EMAIL": "maria@example.ru", "ROLE": "Слушатель курсов"}, {"TITLE": "Заявка: Тестирование ПО — Мария Кузнецова", "COURSE_NAME": "Тестирование ПО", "EDUCATION_FORM": "Смешанная", "OPPORTUNITY": 18000, "CURRENCY_ID": "RUB", "STAGE_ID": "NEW"}),
        ({"NAME": "Дмитрий", "LAST_NAME": "Орлов", "SECOND_NAME": "Сергеевич", "GROUP": "Т9-ИП-25-2", "PHONE": "+7 900 444-55-66", "EMAIL": "dmitry@example.ru", "ROLE": "Слушатель курсов"}, {"TITLE": "Заявка: Веб-разработка — Дмитрий Орлов", "COURSE_NAME": "Веб-разработка", "EDUCATION_FORM": "Очная", "OPPORTUNITY": 20000, "CURRENCY_ID": "RUB", "STAGE_ID": "NEW"}),
    ]
    for number, (listener, request) in enumerate(scenarios, start=1):
        print(f"\nТест {number}/4: {listener['NAME']} {listener['LAST_NAME']}")
        register_listener_and_application(webhook_url, listener, request)

    # Пятый сценарий намеренно направлен на закрытый порт, чтобы проверить RequestException.
    print("\nТест 5: проверка недоступного CRM-сервера")
    register_listener_and_application("http://127.0.0.1:1/rest/1/test/", scenarios[0][0], scenarios[0][1])


if __name__ == "__main__":
    main()
