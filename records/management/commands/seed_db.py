from datetime import date
from django.db import transaction
from django.core.management.base import BaseCommand
from records.models import Department, StudyGroup, Student, Grade, Subject

NAMES = """Аверина Анна Игоревна
Белов Павел Петрович
Власов Илья Юрьевич
Горина Алла Ивановна
Денисов Андрей Олегович
Ефимова Вера Сергеевна
Жуков Виктор Игоревич
Зотова Мария Павловна
Иванова Елена Ильинична
Карпов Даниил Иванович
Лукина Анна Львовна
Морозов Олег Петрович
Никитин Кирилл Игоревич
Орлова Яна Андреевна
Панов Иван Олегович
Романова Полина Олеговна
Смирнов Алексей Иванович
Титова Дарья Сергеевна
Уткин Максим Ильич
Фролова Софья Вадимовна""".splitlines()


class Command(BaseCommand):
    @transaction.atomic
    def handle(self, **kwargs):
        dep = Department.objects.get_or_create(
            code="АСУ", defaults={"name": "Автоматизированные системы управления"}
        )[0]
        groups = [
            StudyGroup.objects.get_or_create(
                code=f"Т9-ИП-{26-i}-2", defaults=dict(course=i, department=dep)
            )[0]
            for i in range(1, 4)
        ]
        subjects = [
            Subject.objects.get_or_create(title=t, defaults=dict(credits=4))[0]
            for t in ["Математика", "Базы данных", "Программирование", "Сети", "Физика"]
        ]
        for i, name in enumerate(NAMES):
            s = Student.objects.get_or_create(
                record_id=f"25-{101+i}",
                defaults=dict(full_name=name, group=groups[i % 3]),
            )[0]
            for j, subject in enumerate(subjects):
                marks = ["55555", "34432", "45454", "23334", "43545", "54444", "33223"][
                    i % 7
                ]
                Grade.objects.get_or_create(
                    student=s,
                    subject=subject,
                    semester=1 + j // 3,
                    defaults=dict(
                        grade=int(marks[j]),
                        exam_date=date(
                            2025 - i % 3 + j // 3, 12 if j < 3 else 6, 10 + j
                        ),
                    ),
                )
