"""Ajustes solo para las pruebas: SQLite en memoria y tablas creadas desde los modelos."""
import os

os.environ.setdefault("DJANGO_SECRET_KEY", "clave-de-prueba-django")
os.environ.setdefault("POSTGRES_DB", "x")
os.environ.setdefault("DJANGO_DB_USER", "x")
os.environ.setdefault("DJANGO_DB_PASSWORD", "x")
os.environ.setdefault("JWT_SECRET_KEY", "clave-jwt-de-prueba-con-largo-suficiente-123456")
os.environ.setdefault("JWT_ISSUER", "elcortijo-test")
os.environ.setdefault("JWT_EXPIRES_MINUTES", "10")

from .settings import *  # noqa: E402,F401,F403

DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
MIGRATION_MODULES = {"api": None}
TEST_RUNNER = "config.test_runner.RunnerConEsquemaExterno"
OAUTH = {
    "google": {"client_id": "gid", "client_secret": "gsecret"},
    "github": {"client_id": "hid", "client_secret": "hsecret"},
}
