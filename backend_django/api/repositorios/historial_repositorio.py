"""Consultas del historial de compras (HU-07). Solo lectura y sin reglas de negocio."""
from ..models import DetallePedido, Pedido


def pedidos_de_cliente(cliente_id, estado, orden, desde, cantidad):
    """Devuelve (pedidos de la pagina, total que cumple el filtro). Solo los del cliente indicado."""
    consulta = Pedido.objects.filter(cliente_id=cliente_id)
    if estado:
        consulta = consulta.filter(estado=estado)
    desempate = "-id" if orden.startswith("-") else "id"
    return list(consulta.order_by(orden, desempate)[desde:desde + cantidad]), consulta.count()


def buscar_pedido(pedido_id):
    return Pedido.objects.filter(pk=pedido_id).first()


def lineas_de(pedido_ids):
    """{pedido_id: [DetallePedido con su plato]}, en el orden en que se crearon."""
    filas = DetallePedido.objects.filter(pedido_id__in=pedido_ids).select_related("plato").order_by("id")
    agrupadas = {}
    for fila in filas:
        agrupadas.setdefault(fila.pedido_id, []).append(fila)
    return agrupadas
