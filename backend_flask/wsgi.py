"""Punto de entrada de gunicorn: `gunicorn wsgi:app`."""
from api import crear_app

app = crear_app()
