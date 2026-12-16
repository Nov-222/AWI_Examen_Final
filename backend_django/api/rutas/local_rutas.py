"""Rutas para abrir y cerrar el local (HU-10)."""
from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.errores import ApiError
from ..comun.http import leer_json, metodo_y_errores
from ..servicios import local_servicio


@metodo_y_errores("GET")
@requiere_sesion(roles=["cocina"])  # el administrador tiene asignado tambien el rol cocina
def estado(request):
    return JsonResponse(local_servicio.ver_local())


@metodo_y_errores("POST")
@requiere_sesion(roles=["cocina"])
def abrir(request):
    confirmados = leer_json(request).get("habilitar", [])
    if not isinstance(confirmados, list) or not all(type(i) is int for i in confirmados):
        raise ApiError(400, "VAL-02", "El campo 'habilitar' debe ser una lista de platos.")
    return JsonResponse(local_servicio.abrir(request.usuario_id, confirmados))


@metodo_y_errores("POST")
@requiere_sesion(roles=["cocina"])
def cerrar(request):
    return JsonResponse(local_servicio.cerrar(request.usuario_id))


urlpatterns = [
    path("cocina/local", estado),
    path("cocina/local/abrir", abrir),
    path("cocina/local/cerrar", cerrar),
]
