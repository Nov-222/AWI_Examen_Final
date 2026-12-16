"""Ruta para finalizar la compra (HU-06). Aqui solo se valida el formato; las reglas estan en el servicio."""
import re

from django.http import JsonResponse
from django.urls import path

from ..comun.autenticacion import requiere_sesion
from ..comun.errores import ApiError
from ..comun.http import leer_json, metodo_y_errores
from ..reglas import MAX_CARACTERES_MODIFICACIONES
from ..servicios import pedido_servicio

HORA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
MAX_LINEAS = 50
MAX_CANTIDAD = 1000


def _error(mensaje):
    return ApiError(400, "VAL-02", mensaje)


def _entero_positivo(valor, campo, maximo):
    if isinstance(valor, bool) or not isinstance(valor, int) or not 1 <= valor <= maximo:
        raise _error(f"El campo '{campo}' debe ser un numero entero entre 1 y {maximo}.")
    return valor


def _lineas(platos):
    if not isinstance(platos, list) or not platos:
        raise _error("El pedido debe tener al menos un plato.")
    if len(platos) > MAX_LINEAS:
        raise _error("El pedido tiene demasiados platos distintos.")
    lineas = []
    for linea in platos:
        if not isinstance(linea, dict):
            raise _error("Hay un plato con formato incorrecto.")
        lineas.append((_entero_positivo(linea.get("plato_id"), "plato_id", 32767),
                       _entero_positivo(linea.get("cantidad"), "cantidad", MAX_CANTIDAD)))
    if len({plato_id for plato_id, _ in lineas}) != len(lineas):
        raise _error("Un plato no puede repetirse en el pedido.")
    return lineas


def _modificaciones(valor):
    if valor is None:
        return ""
    if not isinstance(valor, str):
        raise _error("Las modificaciones deben ser texto.")
    valor = valor.strip()
    if len(valor) > MAX_CARACTERES_MODIFICACIONES:
        raise _error(f"Las modificaciones no pueden pasar de {MAX_CARACTERES_MODIFICACIONES} caracteres.")
    return valor


def _hora(valor):
    if not isinstance(valor, str) or not HORA.match(valor):
        raise _error("La hora de recojo debe tener el formato HH:MM.")
    return valor


@metodo_y_errores("POST")
@requiere_sesion(roles=["cliente"])
def pedidos(request):
    datos = leer_json(request)
    pedido = pedido_servicio.crear_pedido(
        request.usuario_id,
        _lineas(datos.get("platos")),
        _modificaciones(datos.get("modificaciones")),
        _hora(datos.get("hora_recojo")),
    )
    return JsonResponse(pedido, status=201)


urlpatterns = [path("pedidos", pedidos)]
