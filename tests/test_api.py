from records.models import Student, StudyGroup, Subject, UserPreferences

url = "/api/students/"


def test_crud(api):
    group = StudyGroup.objects.first()
    data = dict(full_name="Петров Иван", record_id="27-321", group=group.pk)
    assert api.post(url, dict(data, full_name="A")).status_code == 400
    r = api.post(url, data)
    assert r.status_code == 201
    assert api.post(url, data).status_code == 400
    path = url + str(r.data["id"]) + "/"
    assert api.get(path).data["full_name"] == data["full_name"]
    assert api.put(path, data).status_code == 200
    assert api.patch(path, {"email": "i@example.com"}).status_code == 200
    assert api.delete(path).status_code == 204
    assert api.get(path).status_code == 404


def test_search(api):
    rows = api.get(
        url, dict(ordering="-gpa", status="scholar", course=1, page_size=2)
    ).json()
    assert len(rows) == 2 and rows[0]["gpa"] >= rows[1]["gpa"] >= 4
    assert api.get(url, dict(search="АВЕРИНА", group="Т9-ИП-25-2")).json()[0][
        "excellent"
    ]
    assert len(api.get(url, dict(search="25-101")).json()) == 1
    assert api.get(url, dict(ordering="unknown")).status_code == 400


def test_transfer(api):
    target = StudyGroup.objects.get(course=2)
    for number, expected in [("25-104", 400), ("25-101", 200)]:
        st = Student.objects.get(record_id=number)
        path = f"{url}{st.id}/"
        assert api.patch(path, {"group": target.pk}).status_code == 400
        assert api.post(path + "promote/", {"group": target.pk}).status_code == expected
    assert Student.objects.get(record_id="25-104").group.course == 1


def test_relations(api):
    g = api.get("/api/groups/").json()[0]
    path = "/api/groups/" + str(g["id"]) + "/"
    assert api.patch(path, {"course": 5}).status_code == 400
    assert api.delete(path).status_code == 400
    assert api.post("/api/groups/", dict(g, code="Z")).status_code == 201
    grades = "/api/grades/"
    d = dict(
        student=Student.objects.first().pk,
        subject=Subject.objects.first().pk,
        grade=4,
        semester=3,
        exam_date="2026-11-12",
    )
    assert api.post(grades, dict(d, grade=6)).status_code == 400
    assert api.post(grades, d).status_code == 201
    assert len(api.get(grades).json()) == 101


def test_preferences(api):
    assert "Студенты" in api.get("/").content.decode()
    assert api.post("/preferences/", {"page_size": -1}).status_code == 400
    assert (
        api.post(
            "/preferences/", dict(theme="dark", status="debtor", page_size=5)
        ).status_code
        == 200
    )
    assert 'class="dark"' in api.get("/").content.decode()
    assert UserPreferences.objects.get().status == "debtor"
    assert api.get("/api/docs/").status_code == 200
