"""Rutas del historial de compras (HU-07). Aqui solo se valida el formato; el servicio decide el resto."""
from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.errores import ApiError
from ..comun.http import metodo_y_errores
from ..servicios import historial_servicio

ORDENES = ("-creado_en", "creado_en")
ESTADOS = ("pendiente", "en_preparacion", "preparado", "recogido", "no_recogido", "reembolsado")


def _entero(request, campo, defecto, maximo):
    texto = request.GET.get(campo, str(defecto))
    if not (texto.isascii() and texto.isdigit() and len(texto) <= 6 and 1 <= int(texto) <= maximo):
        raise ApiError(400, "VAL-02", f"El campo '{campo}' debe ser un numero entre 1 y {maximo}.")
    return int(texto)


@metodo_y_errores("GET")
@requiere_sesion(roles=["cliente"])
def mis_pedidos(request):
    orden = request.GET.get("ordering", "-creado_en")
    if orden not in ORDENES:
        raise ApiError(400, "VAL-02", "El orden no es valido.")
    estado = request.GET.get("estado", "").strip()
    if estado and estado not in ESTADOS:
        raise ApiError(400, "VAL-02", "El estado no es valido.")
    return JsonResponse(historial_servicio.listar_mis_pedidos(
        request.usuario_id, estado, orden,
        _entero(request, "page", 1, 100000),
        _entero(request, "page_size", 10, 50),
    ))


@metodo_y_errores("GET")
@requiere_sesion(roles=["cliente"])
def un_pedido(request, pedido_id):
    return JsonResponse(historial_servicio.ver_pedido(request.usuario_id, pedido_id))


urlpatterns = [
    path("mis-pedidos", mis_pedidos),
    path("mis-pedidos/<int:pedido_id>", un_pedido),
]
