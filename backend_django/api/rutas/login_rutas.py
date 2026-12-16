"""Rutas de ingreso (HU-01). Reciben, validan el formato y delegan en el servicio."""
from django.http import JsonResponse
from django.urls import path

from ..comun.http import leer_json, metodo_y_errores, texto_obligatorio
from ..servicios import login_servicio


@metodo_y_errores("POST")
def login(request):
    datos = leer_json(request)
    return JsonResponse(login_servicio.login_con_clave(texto_obligatorio(datos, "email"), texto_obligatorio(datos, "password")))


@metodo_y_errores("POST")
def refresh(request):
    datos = leer_json(request)
    return JsonResponse(login_servicio.renovar_acceso(texto_obligatorio(datos, "refresh_token")))


@metodo_y_errores("POST")
def canjear_codigo(request):
    datos = leer_json(request)
    return JsonResponse(login_servicio.canjear_codigo(texto_obligatorio(datos, "codigo")))


urlpatterns = [
    path("auth/login", login),
    path("auth/refresh", refresh),
    path("auth/canjear-codigo", canjear_codigo),
]
