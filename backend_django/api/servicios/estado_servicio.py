"""Cambio de estado de un pedido desde cocina (HU-09)."""
from django.db import transaction
from django.utils import timezone

from .. import reglas
from ..comun.errores import ApiError, PEDIDO_INEXISTENTE, TRANSICION_INVALIDA
from ..repositorios import estado_repositorio as estado_repo


def cambiar_estado(usuario_id, pedido_id, datos):
    reglas.exigir_modificaciones_sin_cambios(datos)  # RN-01
    nuevo = datos["estado"]
    with transaction.atomic():
        pedido = estado_repo.bloquear_pedido(pedido_id)
        if pedido is None:
            raise ApiError(404, *PEDIDO_INEXISTENTE)
        reglas.exigir_pedido_modificable(pedido.estado)  # RN-10
        anterior = pedido.estado
        if not reglas.transicion_de_cocina_permitida(anterior, nuevo):
            raise ApiError(422, *TRANSICION_INVALIDA)
        estado_repo.guardar_estado(pedido, nuevo, timezone.now() if nuevo == "recogido" else pedido.hora_salida)
        estado_repo.registrar_cambio(usuario_id, pedido.id, anterior, nuevo)
        advertencia = None
        if nuevo == "en_preparacion":  # se cuenta despues de guardar: incluye este pedido
            advertencia = reglas.advertencia_de_cocina(estado_repo.platos_en_preparacion())  # RN-16
    return {"id": pedido.id, "estado": nuevo, "advertencia": advertencia}
