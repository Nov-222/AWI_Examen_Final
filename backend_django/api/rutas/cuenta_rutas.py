"""Rutas del registro y de la cuenta del cliente (HU-02)."""
from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.http import leer_json, metodo_y_errores
from ..comun.validaciones import validar_perfil, validar_registro
from ..servicios import cuenta_servicio


@metodo_y_errores("POST")
def registro(request):
    datos = validar_registro(leer_json(request))
    return JsonResponse(cuenta_servicio.registrar_cliente(datos), status=201)


@metodo_y_errores("PATCH")
@requiere_sesion(roles=["cliente"])
def perfil(request):
    # Solo la cuenta del token: el cuerpo no puede nombrar a otro usuario.
    datos = validar_perfil(leer_json(request))
    return JsonResponse(cuenta_servicio.completar_perfil(request.usuario_id, datos))


urlpatterns = [
    path("auth/registro", registro),
    path("cuenta/perfil", perfil),
]
