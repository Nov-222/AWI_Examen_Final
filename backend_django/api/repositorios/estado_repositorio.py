"""Escrituras del cambio de estado (HU-09). Sin reglas de negocio."""
from django.db.models import Sum

from ..models import Auditoria, DetallePedido, Pedido


def bloquear_pedido(pedido_id):
    """El pedido bloqueado hasta que termine la transaccion (dos cocineros no lo avanzan a la vez), o None."""
    return Pedido.objects.select_for_update().filter(pk=pedido_id).first()


def platos_en_preparacion():
    total = DetallePedido.objects.filter(pedido__estado="en_preparacion").aggregate(total=Sum("cantidad"))["total"]
    return total or 0


def guardar_estado(pedido, estado, hora_salida):
    pedido.estado = estado
    pedido.hora_salida = hora_salida
    pedido.save(update_fields=["estado", "hora_salida"])


def registrar_cambio(usuario_id, pedido_id, anterior, nuevo):
    Auditoria.objects.create(usuario_id=usuario_id, pedido_id=pedido_id, accion="cambio_estado",
                             motivo=f"{anterior}->{nuevo}")
