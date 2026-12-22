"""Продукционная экспертная система для учёта студентов (ЛР № 6)."""

from typing import Any


# База знаний: каждое правило записано в виде условия и действия (forward chaining).
# П1: если оценки отсутствуют, зафиксировать несданную сессию и рекомендацию.
# П2: если есть оценка 2, признать студента должником и запретить академическую стипендию.
# П3: если студент должник, рекомендовать пересдачу и отказать в академической стипендии.
# П4: если оценки есть и минимальная оценка 5, определить статус «отличник».
# П5: если оценки есть и минимальная оценка 4, определить статус «хорошист».
# П6: если оценки есть и минимум 3, определить статус троечника без академической стипендии.
# П7: если отличник посещает не менее 85%, назначить повышенную академическую стипендию.
# П8: отличнику с посещаемостью ниже 85% или хорошисту назначить стандартную стипендию.
# П9: если есть социальная льгота и студент не должник, назначить социальную стипендию.
# П10: если студент не должник и учится на 6 курсе, рекомендовать допуск к ГИА.


def run_expert_system(facts: dict[str, Any]) -> dict[str, Any]:
    """Применить правила к рабочей памяти и вернуть выводы, факты и журнал правил."""
    grades = facts["grades"]
    course = facts["course"]
    attendance = facts["attendance"]
    has_social_benefit = facts["has_social_benefit"]
    results: dict[str, Any] = {
        "student_status": "не определён",
        "session_status": "сессия сдана" if grades else "не определена",
        "academic_scholarship": None,
        "scholarships": [],
        "recommendations": [],
        "fired_rules": [],
    }

    # П1: пустой список не позволяет определить академический статус.
    if not grades:
        results["session_status"] = "сессия не сдана"
        results["recommendations"].append(
            "Допуск к сдаче зачётов и экзаменов; стипендия не рассчитывается до закрытия сессии"
        )
        results["fired_rules"].append("П1")
    else:
        # П2 и П4–П6 взаимоисключающие классификации по минимальной оценке.
        if 2 in grades:
            results["student_status"] = "должник"
            results["academic_scholarship"] = False
            results["fired_rules"].append("П2")
        elif min(grades) == 5:
            results["student_status"] = "отличник"
            results["academic_scholarship"] = True
            results["fired_rules"].append("П4")
        elif min(grades) == 4:
            results["student_status"] = "хорошист"
            results["academic_scholarship"] = True
            results["fired_rules"].append("П5")
        else:
            results["student_status"] = "успевающий (троечник)"
            results["academic_scholarship"] = False
            results["fired_rules"].append("П6")

        if results["student_status"] == "должник":
            results["recommendations"].append(
                "Назначить пересдачу академической задолженности; в академической стипендии отказать"
            )
            results["fired_rules"].append("П3")

        # П7–П8: назначение академической стипендии успевающим студентам.
        if results["student_status"] == "отличник" and attendance >= 85:
            results["scholarships"].append(
                "Повышенная государственная академическая стипендия (100% + надбавка)"
            )
            results["fired_rules"].append("П7")
        elif results["student_status"] == "отличник" or results["student_status"] == "хорошист":
            results["scholarships"].append("Стандартная государственная академическая стипендия")
            results["fired_rules"].append("П8")

        if results["student_status"] == "успевающий (троечник)":
            results["recommendations"].append(
                "Студент переведён на следующий курс без академической стипендии"
            )

        # П9: социальная стипендия дополняет академическую, если нет задолженности.
        if has_social_benefit and results["student_status"] != "должник":
            results["scholarships"].append("Государственная социальная стипендия")
            results["fired_rules"].append("П9")

    # П10: отдельная рекомендация для выпускного курса. Как и в условии правила,
    # применяется также при ещё не определённом статусе (например, до сессии).
    if course == 6 and results["student_status"] != "должник":
        results["recommendations"].append(
            "Допустить студента к государственной итоговой аттестации (выпускной курс)"
        )
        results["fired_rules"].append("П10")

    results["facts"] = dict(facts)
    return results


def _read_integer(prompt: str, minimum: int, maximum: int) -> int:
    """Повторять запрос, пока пользователь не введёт целое число в диапазоне."""
    while True:
        try:
            value = int(input(prompt).strip())
        except ValueError:
            print("Ошибка: введите целое число.")
            continue
        if minimum <= value <= maximum:
            return value
        print(f"Ошибка: допустимый диапазон — от {minimum} до {maximum}.")


def _read_grades() -> list[int]:
    """Прочитать оценки через пробел; пустая строка означает несданную сессию."""
    while True:
        raw = input("Оценки за сессию (2–5 через пробел; пусто, если не сдана): ").strip()
        if not raw:
            return []
        try:
            grades = [int(item) for item in raw.split()]
        except ValueError:
            print("Ошибка: оценки должны быть целыми числами от 2 до 5.")
            continue
        if all(2 <= grade <= 5 for grade in grades):
            return grades
        print("Ошибка: каждая оценка должна находиться в диапазоне 2–5.")


def _read_yes_no(prompt: str) -> bool:
    """Преобразовать русскоязычный ответ да/нет в логическое значение."""
    while True:
        answer = input(prompt).strip().casefold()
        if answer in {"да", "д", "yes", "y"}:
            return True
        if answer in {"нет", "н", "no", "n"}:
            return False
        print("Ошибка: введите «да» или «нет».")


def main() -> None:
    """Интерактивная точка входа консольной экспертной системы."""
    print("=" * 68)
    print("ЭКСПЕРТНАЯ СИСТЕМА «УЧЁТ СТУДЕНТОВ» — ПРОДУКЦИОННАЯ МОДЕЛЬ")
    print("Лабораторная работа № 6 · Вариант 5 · Прямой логический вывод")
    print("=" * 68)
    facts = {
        "grades": _read_grades(),
        "course": _read_integer("Курс обучения (1–6): ", 1, 6),
        "attendance": _read_integer("Посещаемость, % (0–100): ", 0, 100),
        "has_social_benefit": _read_yes_no("Есть право на социальную поддержку (да/нет): "),
    }
    result = run_expert_system(facts)

    print("\nРАБОЧАЯ ПАМЯТЬ (ВВЕДЁННЫЕ ФАКТЫ)")
    print(f"  Оценки: {facts['grades'] if facts['grades'] else 'не введены'}")
    print(f"  Курс: {facts['course']}")
    print(f"  Посещаемость: {facts['attendance']} %")
    print(f"  Социальная льгота: {'да' if facts['has_social_benefit'] else 'нет'}")
    print(f"  Состояние сессии: {result['session_status']}")
    print("\nРЕЗУЛЬТАТЫ ЛОГИЧЕСКОГО ВЫВОДА")
    print(f"  Статус студента: {result['student_status']}")
    print("  Стипендии:")
    if result["scholarships"]:
        for scholarship in result["scholarships"]:
            print(f"    • {scholarship}")
    else:
        print("    • не назначены")
    print("  Рекомендации:")
    if result["recommendations"]:
        for recommendation in result["recommendations"]:
            print(f"    • {recommendation}")
    else:
        print("    • дополнительных рекомендаций нет")
    print(f"  Сработавшие правила: {', '.join(result['fired_rules']) or 'нет'}")


if __name__ == "__main__":
    main()
