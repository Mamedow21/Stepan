import pytest
from django.core.management import call_command
from rest_framework.test import APIClient


@pytest.fixture
def api(db):
    call_command("seed_db")
    return APIClient()
