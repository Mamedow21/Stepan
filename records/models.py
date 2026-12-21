from django.db import models as m
from django.core.validators import MinValueValidator, MaxValueValidator
from src.student import Student as Profile


def bounded(a, b):
    return m.SmallIntegerField(validators=[MinValueValidator(a), MaxValueValidator(b)])


def check(field, a, b):
    return m.CheckConstraint(
        condition=m.Q(**{field + "__range": (a, b)}), name=field + "_range"
    )


class Department(m.Model):
    name = m.CharField(max_length=120)
    code = m.CharField(max_length=16, unique=True)


class StudyGroup(m.Model):
    code = m.CharField(max_length=40, unique=True)
    course = bounded(1, 6)
    department = m.ForeignKey(Department, on_delete=m.PROTECT)

    class Meta:
        constraints = [check("course", 1, 6)]


class Student(m.Model):
    record_id = m.CharField(max_length=20, unique=True)
    full_name = m.CharField(max_length=160)
    group = m.ForeignKey(StudyGroup, on_delete=m.PROTECT)
    email = m.EmailField(blank=True)
    created_at = m.DateTimeField(auto_now_add=True)
    updated_at = m.DateTimeField(auto_now=True)

    def profile(self):
        return Profile(
            self.record_id,
            self.full_name,
            self.group.code,
            self.group.course,
            [g.grade for g in self.grades.all()],
        )

    def promote(self, target):
        if (
            self.profile().is_debtor()
            or target.course != self.group.course + 1
            or target.department_id != self.group.department_id
        ):
            raise ValueError("Проверьте задолженность, кафедру и следующий курс")
        self.group = target
        self.save()


class Subject(m.Model):
    title = m.CharField(max_length=100, unique=True)
    credits = bounded(1, 60)

    class Meta:
        constraints = [check("credits", 1, 60)]


class Grade(m.Model):
    student = m.ForeignKey(Student, on_delete=m.CASCADE, related_name="grades")
    subject = m.ForeignKey(Subject, on_delete=m.PROTECT)
    grade = bounded(2, 5)
    semester = bounded(1, 12)
    exam_date = m.DateField()

    class Meta:
        constraints = [
            check("grade", 2, 5),
            check("semester", 1, 12),
            m.UniqueConstraint(
                fields=["student", "subject", "semester"], name="one_grade"
            ),
        ]


class UserPreferences(m.Model):
    session_key = m.CharField(max_length=64, unique=True)
    default_sort = m.CharField(max_length=20, default="full_name")
    page_size = m.PositiveSmallIntegerField(default=10)
    min_gpa_filter = m.FloatField(default=0)
    theme_mode = m.CharField(max_length=8, default="light")
    status = m.CharField(max_length=16, blank=True, default="")
