"""API de solo lectura (Flask): historial general, ultima jornada, metricas y auditoria.
Las rutas se descubren solas: cada rutas/<tema>_rutas.py expone un `blueprint`."""
import importlib
import pkgutil

from flask import Flask

from . import rutas
from .comun.http import registrar_errores


def crear_app():
    app = Flask(__name__)
    app.json.sort_keys = False
    registrar_errores(app)
    for modulo in pkgutil.iter_modules(rutas.__path__):
        if modulo.name.endswith("_rutas"):
            app.register_blueprint(importlib.import_module(f"{__name__}.rutas.{modulo.name}").blueprint)
    return app
