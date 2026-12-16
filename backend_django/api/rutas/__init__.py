"""Reune solo las rutas de cada archivo *_rutas.py de esta carpeta.
Para agregar una HU se crea su archivo (por ejemplo menu_rutas.py) con su lista `urlpatterns`; no se edita nada aqui."""
import importlib
import pkgutil

urlpatterns = []
for _modulo in sorted(pkgutil.iter_modules(__path__), key=lambda m: m.name):
    if _modulo.name.endswith("_rutas"):
        urlpatterns += importlib.import_module(f"{__name__}.{_modulo.name}").urlpatterns
