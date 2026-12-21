from analytics.ml_module import summary
from records.models import Grade


def test_forecast(api):
    result = api.get("/api/analytics/summary/").json()
    assert result["samples"] == 20 and len(result["risk"]) == 20
    assert all(0 <= v <= 1 for v in result["risk"].values())
    assert result["groups"]["Т9-ИП-25-2"]["mean"] == 3.8
    assert result["subjects"]["Физика"]["50%"] == 4


def test_missing_classes(api):
    Grade.objects.update(grade=4)
    assert summary()["risk"] == {}
    Grade.objects.all().delete()
    assert summary()["samples"] == 0
