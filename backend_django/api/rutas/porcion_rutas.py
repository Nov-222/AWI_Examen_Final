"""Rutas de las porciones del dia (HU-12). Aqui solo se valida el formato."""
from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.errores import ApiError, PLATO_NO_ENCONTRADO
from ..comun.http import leer_json, metodo_y_errores
from ..servicios import porcion_servicio

ROLES = ("cocina", "administrador")
MAX_ID = 32767  # el id de plato es smallint
MAX_PORCIONES = 10000  # limite de formato


def _entero(request, campo, defecto, maximo):
    texto = request.GET.get(campo, str(defecto))
    if not (texto.isascii() and texto.isdigit() and len(texto) <= 6 and 1 <= int(texto) <= maximo):
        raise ApiError(400, "VAL-02", f"El campo '{campo}' debe ser un numero entre 1 y {maximo}.")
    return int(texto)


@metodo_y_errores("GET")
@requiere_sesion(roles=ROLES)
def porciones(request):
    nombre = request.GET.get("nombre", "").strip()
    if len(nombre) > 80:
        raise ApiError(400, "VAL-02", "El nombre a buscar no puede pasar de 80 caracteres.")
    return JsonResponse(porcion_servicio.listar(
        nombre, _entero(request, "page", 1, 100000), _entero(request, "page_size", 20, 50)))


@metodo_y_errores("PATCH")
@requiere_sesion(roles=ROLES)
def porcion(request, plato_id):
    if plato_id > MAX_ID:
        raise ApiError(404, *PLATO_NO_ENCONTRADO)
    totales = leer_json(request).get("porciones_totales")
    if type(totales) is not int or not 0 <= totales <= MAX_PORCIONES:
        raise ApiError(400, "VAL-02", f"Las porciones deben ser un numero entero entre 0 y {MAX_PORCIONES}.")
    return JsonResponse(porcion_servicio.registrar(plato_id, totales))


urlpatterns = [
    path("cocina/porciones", porciones),
    path("cocina/porciones/<int:plato_id>", porcion),
]
