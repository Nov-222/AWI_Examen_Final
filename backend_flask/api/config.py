"""Configuracion de Flask. Todo viene de variables de entorno. Flask solo recibe las suyas (FLASK_DB_*, JWT_*):
nunca las claves de Django (ARTEFACTO.md, seccion 2)."""
import os


def _env(nombre, defecto=None):
    valor = os.environ.get(nombre, defecto)
    if valor is None:
        raise RuntimeError(f"Falta la variable de entorno {nombre}")
    return valor


# Base de datos: el usuario de Flask solo puede leer.
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = os.environ.get("DB_PORT", "5432")
DB_NAME = _env("POSTGRES_DB")
DB_USER = _env("FLASK_DB_USER")
DB_PASSWORD = _env("FLASK_DB_PASSWORD")

# Token: las mismas variables que Django. Flask solo verifica; nunca firma.
JWT_SECRET_KEY = _env("JWT_SECRET_KEY")
JWT_ISSUER = _env("JWT_ISSUER")
JWT_ALGORITHM = "HS256"
