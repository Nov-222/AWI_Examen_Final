"""Rutas de la cuenta propia y del cierre de sesion (HU-03)."""
from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.http import leer_json, metodo_y_errores, texto_obligatorio
from ..servicios import sesion_servicio


@metodo_y_errores("GET")
@requiere_sesion()  # cualquier rol, siempre la cuenta del token
def cuenta(request):
    respuesta = JsonResponse(sesion_servicio.ver_cuenta(request.usuario_id))
    respuesta["Cache-Control"] = "no-store"  # para que el navegador no guarde datos personales
    return respuesta


@metodo_y_errores("POST")
def logout(request):
    # Sin token de acceso: puede haber vencido. El de refresco es la prueba de la sesion.
    datos = leer_json(request)
    sesion_servicio.cerrar_sesion(texto_obligatorio(datos, "refresh_token"))
    return JsonResponse({})


urlpatterns = [
    path("cuenta", cuenta),
    path("auth/logout", logout),
]
