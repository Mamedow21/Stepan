import os
import socket
from pathlib import Path
from django.core.management.utils import get_random_secret_key

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY") or get_random_secret_key()
DEBUG = os.getenv("DEBUG", "1") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
    "rest_framework",
    "drf_spectacular",
    "drf_spectacular_sidecar",
    "records",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
]
ROOT_URLCONF = "webapp.urls"
TEMPLATES = [
    dict(BACKEND="django.template.backends.django.DjangoTemplates", APP_DIRS=True)
]
STATIC_URL = "/static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "ru"
TIME_ZONE = "Europe/Moscow"
REST_FRAMEWORK = {"DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema"}
SPECTACULAR_SETTINGS = dict(
    TITLE="Учёт студентов",
    VERSION="1.2.0",
    SWAGGER_UI_DIST="SIDECAR",
    SWAGGER_UI_FAVICON_HREF="SIDECAR",
)
engine = os.getenv("DB_ENGINE", "auto")
host = os.getenv("DB_HOST", "127.0.0.1")
port = int(os.getenv("DB_PORT", "5432"))
if engine == "auto":
    try:
        socket.create_connection((host, port), timeout=1).close()
        engine = "postgresql"
    except OSError:
        engine = "sqlite"
if engine == "sqlite":
    DATABASES = {
        "default": dict(
            ENGINE="django.db.backends.sqlite3", NAME=BASE_DIR / "local.sqlite3"
        )
    }
elif engine == "postgresql":
    DATABASES = {
        "default": dict(
            ENGINE="django.db.backends.postgresql",
            NAME=os.getenv("DB_NAME", "students"),
            USER=os.getenv("DB_USER", "postgres"),
            PASSWORD=os.getenv("DB_PASSWORD", ""),
            HOST=host,
            PORT=port,
        )
    }
else:
    raise ValueError("DB_ENGINE: auto, sqlite, postgresql")
