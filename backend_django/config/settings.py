"""Configuracion de Django. Todo lo secreto viene de variables de entorno (.env, fuera del repositorio)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _env(nombre, defecto=None):
    valor = os.environ.get(nombre, defecto)
    if valor is None:
        raise RuntimeError(f"Falta la variable de entorno {nombre}")
    return valor


SECRET_KEY = _env("DJANGO_SECRET_KEY")
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = [h for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h]

# Solo la app propia: la autenticacion es por JWT, sin sesiones ni admin de Django.
INSTALLED_APPS = ["api"]
MIDDLEWARE = []
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": _env("POSTGRES_DB"),
        "USER": _env("DJANGO_DB_USER"),
        "PASSWORD": _env("DJANGO_DB_PASSWORD"),
        "HOST": os.environ.get("DB_HOST", "db"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
TIME_ZONE = "UTC"  # Se guarda en UTC; la zona America/La_Paz se aplica al mostrar.

# Token (ARTEFACTO.md, seccion 3). Las mismas tres variables las usa Flask.
JWT_SECRET_KEY = _env("JWT_SECRET_KEY")
JWT_ISSUER = _env("JWT_ISSUER")
JWT_EXPIRES_MINUTES = int(_env("JWT_EXPIRES_MINUTES"))
JWT_ALGORITHM = "HS256"
JWT_REFRESH_HOURS = int(os.environ.get("JWT_REFRESH_HOURS", "12"))  # "dura la jornada"
CODIGO_OAUTH_SEGUNDOS = 60

# OAuth
BACKEND_PUBLIC_URL = os.environ.get("BACKEND_PUBLIC_URL", "http://localhost:8000").rstrip("/")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5173").rstrip("/")
OAUTH = {
    "google": {
        "client_id": os.environ.get("GOOGLE_CLIENT_ID", ""),
        "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET", ""),
    },
    "github": {
        "client_id": os.environ.get("GITHUB_CLIENT_ID", ""),
        "client_secret": os.environ.get("GITHUB_CLIENT_SECRET", ""),
    },
}
