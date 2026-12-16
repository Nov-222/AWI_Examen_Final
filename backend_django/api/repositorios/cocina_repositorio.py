"""Consultas del tablero de cocina (HU-08). Solo lectura y sin reglas de negocio."""
from ..models import DetallePedido, Pedido


def pedidos_en(estados, orden, limite):
    """Los primeros `limite` pedidos de esos estados, con su cliente, segun `orden` (tupla de campos)."""
    return list(Pedido.objects.filter(estado__in=estados).select_related("cliente").order_by(*orden)[:limite])


def contar(estados):
    return Pedido.objects.filter(estado__in=estados).count()


def buscar_pedido(pedido_id):
    return Pedido.objects.filter(pk=pedido_id).select_related("cliente").first()


def lineas_de(pedido_ids):
    """{pedido_id: [DetallePedido con su plato]}, en el orden en que se crearon."""
    filas = DetallePedido.objects.filter(pedido_id__in=pedido_ids).select_related("plato").order_by("id")
    agrupadas = {}
    for fila in filas:
        agrupadas.setdefault(fila.pedido_id, []).append(fila)
    return agrupadas
