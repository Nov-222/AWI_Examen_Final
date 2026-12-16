"""Rutas de cocina (HU-08). Solo lectura; cambiar el estado de un pedido es de HU-09."""
from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.http import metodo_y_errores
from ..servicios import cocina_servicio


@metodo_y_errores("GET")
@requiere_sesion(roles=["cocina"])  # el administrador tiene asignado tambien el rol cocina
def tablero(request):
    return JsonResponse(cocina_servicio.ver_tablero())


@metodo_y_errores("GET")
@requiere_sesion(roles=["cocina"])
def detalle(request, pedido_id):
    return JsonResponse(cocina_servicio.ver_pedido(pedido_id))


urlpatterns = [
    path("cocina/pedidos", tablero),
    path("cocina/pedidos/<int:pedido_id>", detalle),
]
