"""Ruta del cambio de estado de un pedido (HU-09)."""
from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.http import leer_json, metodo_y_errores, texto_obligatorio
from ..servicios import estado_servicio


@metodo_y_errores("PATCH")
@requiere_sesion(roles=["cocina"])
def estado(request, pedido_id):
    datos = leer_json(request)
    datos["estado"] = texto_obligatorio(datos, "estado")
    return JsonResponse(estado_servicio.cambiar_estado(request.usuario_id, pedido_id, datos))


urlpatterns = [path("cocina/pedidos/<int:pedido_id>/estado", estado)]
