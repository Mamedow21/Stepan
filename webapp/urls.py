from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from records import views

router = DefaultRouter()
router.register("students", views.Students)
router.register("grades", views.Grades)
router.register("groups", views.Groups)
urlpatterns = [
    path("", views.home),
    path("preferences/", views.save),
    path("api/", include(router.urls)),
    path("api/analytics/summary/", views.analytics),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema")),
]
