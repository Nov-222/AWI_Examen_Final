"""Rutas para habilitar y deshabilitar platos (HU-11). Aqui solo se valida el formato."""
from django.http import JsonResponse
from django.urls import path

from .. import reglas
from ..comun.autenticacion import requiere_sesion
from ..comun.errores import ApiError, PLATO_NO_ENCONTRADO
from ..comun.http import leer_json, metodo_y_errores
from ..servicios import plato_servicio

MAX_ID = 32767  # el id de plato es smallint


def _entero(request, campo, defecto, maximo):
    texto = request.GET.get(campo, str(defecto))
    if not (texto.isascii() and texto.isdigit() and len(texto) <= 6 and 1 <= int(texto) <= maximo):
        raise ApiError(400, "VAL-02", f"El campo '{campo}' debe ser un numero entre 1 y {maximo}.")
    return int(texto)


def _habilitado(request):
    valor = request.GET.get("habilitado", "")
    if valor == "":
        return None
    if valor not in ("true", "false"):
        raise ApiError(400, "VAL-02", "El filtro 'habilitado' debe ser true o false.")
    return valor == "true"


@metodo_y_errores("GET")
@requiere_sesion(roles=reglas.ROLES_QUE_GESTIONAN_PLATOS)  # RN-03
def platos(request):
    nombre = request.GET.get("nombre", "").strip()
    if len(nombre) > 80:
        raise ApiError(400, "VAL-02", "El nombre a buscar no puede pasar de 80 caracteres.")
    return JsonResponse(plato_servicio.listar(
        nombre, _habilitado(request), _entero(request, "page", 1, 100000), _entero(request, "page_size", 20, 50)))


@metodo_y_errores("PATCH")
@requiere_sesion(roles=reglas.ROLES_QUE_GESTIONAN_PLATOS)  # RN-03
def plato(request, plato_id):
    if plato_id > MAX_ID:
        raise ApiError(404, *PLATO_NO_ENCONTRADO)
    habilitado = leer_json(request).get("habilitado")
    if type(habilitado) is not bool:
        raise ApiError(400, "VAL-02", "El campo 'habilitado' debe ser true o false.")
    return JsonResponse(plato_servicio.cambiar_habilitado(plato_id, habilitado))


urlpatterns = [
    path("cocina/platos", platos),
    path("cocina/platos/<int:plato_id>", plato),
]
