"""Ruta del menu (HU-04)."""
from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.errores import ApiError
from ..comun.http import metodo_y_errores
from ..servicios import menu_servicio

ORDENES = ("nombre", "-nombre", "precio", "-precio")


def _entero(request, campo, defecto, maximo):
    texto = request.GET.get(campo, str(defecto))
    if not (texto.isascii() and texto.isdigit() and len(texto) <= 6 and 1 <= int(texto) <= maximo):
        raise ApiError(400, "VAL-02", f"El campo '{campo}' debe ser un numero entre 1 y {maximo}.")
    return int(texto)


@metodo_y_errores("GET")
@requiere_sesion(roles=["cliente"])
def menu(request):
    orden = request.GET.get("ordering", "nombre")
    if orden not in ORDENES:
        raise ApiError(400, "VAL-02", "El orden no es valido.")
    return JsonResponse(menu_servicio.ver_menu(
        request.usuario_id,
        request.GET.get("nombre", "").strip(),
        orden,
        _entero(request, "page", 1, 100000),
        _entero(request, "page_size", 10, 50),
    ))


urlpatterns = [path("menu", menu)]
