from django.shortcuts import render
from django.db import connection, transaction
from django.db.models.deletion import ProtectedError
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from rest_framework import serializers as s, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter
from src.student import Student as Profile
from src.errors import ValidationError
from analytics.ml_module import summary
from .models import StudyGroup, Student, Grade, Subject, UserPreferences


class StudentData(s.ModelSerializer):
    class Meta:
        model = Student
        fields = "__all__"

    def validate(self, attrs):
        for key, validator in [
            ("record_id", Profile._validate_record_id),
            ("full_name", Profile._validate_full_name),
        ]:
            if key in attrs:
                try:
                    attrs[key] = validator(attrs[key])
                except ValidationError as err:
                    raise s.ValidationError({key: str(err)})
        if (
            self.instance
            and "group" in attrs
            and attrs["group"].course != self.instance.group.course
        ):
            raise s.ValidationError("Используйте перевод на следующий курс")
        return attrs

    def to_representation(self, obj):
        p = obj.profile()
        return dict(
            super().to_representation(obj),
            course=p.course,
            code=p.group,
            gpa=p.average(),
            excellent=p.is_excellent(),
            debtor=p.is_debtor(),
            scholar=p.has_scholarship(),
        )


class GroupData(s.ModelSerializer):
    class Meta:
        model = StudyGroup
        fields = "__all__"

    def validate_course(self, value):
        if (
            self.instance
            and value != self.instance.course
            and self.instance.student_set.exists()
        ):
            raise s.ValidationError("Группа не пуста")
        return value


class GradeData(s.ModelSerializer):
    class Meta:
        model = Grade
        fields = "__all__"


class Groups(viewsets.ModelViewSet):
    queryset = StudyGroup.objects.order_by("code")
    serializer_class = GroupData

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise s.ValidationError("Группа не пуста")


class Grades(viewsets.ModelViewSet):
    queryset = Grade.objects.order_by("pk")
    serializer_class = GradeData


class Transfer(s.Serializer):
    group = s.PrimaryKeyRelatedField(queryset=StudyGroup.objects.all())


class Filters(s.Serializer):
    ordering = s.ChoiceField(
        choices=[
            prefix + name
            for name in ("full_name", "group", "course", "gpa")
            for prefix in ("", "-")
        ],
        default="full_name",
    )
    status = s.ChoiceField(choices=["", "excellent", "debtor", "scholar"], default="")
    min_gpa = s.FloatField(min_value=0, max_value=5, default=0)
    page_size = s.IntegerField(min_value=1, max_value=100, default=10)
    page = s.IntegerField(min_value=1, default=1)
    theme = s.ChoiceField(choices=["light", "dark"], default="light")


class Students(viewsets.ModelViewSet):
    queryset = (
        Student.objects.select_related("group")
        .prefetch_related("grades")
        .order_by("id")
    )
    serializer_class = StudentData

    @extend_schema(
        parameters=[
            Filters,
            OpenApiParameter("group"),
            OpenApiParameter("course"),
            OpenApiParameter("search"),
        ]
    )
    def list(self, request):
        q = request.query_params
        f = Filters(data=q)
        f.is_valid(raise_exception=True)
        v = f.validated_data
        term = q.get("search", "").strip().casefold()
        rows = [
            r
            for r in self.get_serializer(self.get_queryset(), many=True).data
            if (not q.get("group") or q["group"] in [r["code"], str(r["group"])])
            and (not q.get("course") or q["course"] == str(r["course"]))
            and (not v["status"] or r[v["status"]])
            and r["gpa"] >= v["min_gpa"]
            and term in (r["full_name"] + " " + r["record_id"]).casefold()
        ]
        order = v["ordering"]
        key = order.lstrip("-")
        rows.sort(
            key=lambda r: r["code" if key == "group" else key],
            reverse=order.startswith("-"),
        )
        total = len(rows)
        if "page" in q or "page_size" in q:
            start = (v["page"] - 1) * v["page_size"]
            rows = rows[start : start + v["page_size"]]
        return Response(rows, headers={"X-Total-Count": total})

    @extend_schema(request=Transfer, responses=StudentData)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def promote(self, request, pk=None):
        data = Transfer(data=request.data)
        data.is_valid(raise_exception=True)
        student = self.get_object()
        try:
            student.promote(data.validated_data["group"])
        except ValueError as e:
            raise s.ValidationError(str(e))
        return Response(StudentData(student).data)


@extend_schema(responses=dict)
@api_view(["GET"])
def analytics(request):
    return Response(summary())


def prefs(request):
    if not request.session.get("portal"):
        request.session["portal"] = True
        request.session.save()
    return UserPreferences.objects.get_or_create(
        session_key=request.session.session_key
    )[0]


@require_POST
def save(request):
    form = Filters(data=request.POST)
    if not form.is_valid():
        return JsonResponse(form.errors, status=400)
    p = prefs(request)
    v = form.validated_data
    p.default_sort = v["ordering"]
    p.status = v["status"]
    p.page_size = v["page_size"]
    p.min_gpa_filter = v["min_gpa"]
    p.theme_mode = v["theme"]
    p.save()
    return JsonResponse({"saved": True})


def home(request):
    return render(
        request,
        "home.html",
        dict(
            p=prefs(request),
            db=connection.display_name,
            groups=StudyGroup.objects.order_by("course"),
            subjects=Subject.objects.all(),
            count=Student.objects.count(),
            grades=Grade.objects.count(),
        ),
    )
