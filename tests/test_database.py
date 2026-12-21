import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction, connection
from django.db.migrations.executor import MigrationExecutor
from records.models import Grade, Student


def test_repeat(api):
    call_command("seed_db")
    assert Student.objects.count() == 20 and Grade.objects.count() == 100


@pytest.mark.parametrize("value", [1, 6])
def test_constraint(api, value):
    with pytest.raises(IntegrityError), transaction.atomic():
        Grade.objects.update(grade=value)


@pytest.mark.django_db(transaction=True)
def test_upgrade():
    ex = MigrationExecutor(connection)
    before = [("records", "0001_initial")]
    apps = ex.migrate(before).apps
    dep = apps.get_model("records", "Department").objects.create(code="X", name="X")
    group = apps.get_model("records", "StudyGroup").objects.create(
        code="Y", course=1, department=dep
    )
    apps.get_model("records", "Student").objects.create(
        record_id="1", full_name="A B", group=group
    )
    MigrationExecutor(connection).migrate([("records", "0002_student_email")])
    assert Student.objects.get(record_id="1").email == ""
