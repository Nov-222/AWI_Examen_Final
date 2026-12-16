"""Escrituras y consultas de pedidos (HU-06). Sin reglas de negocio."""
from django.db.models import F

from ..models import DetallePedido, DisponibilidadDiaria, Pedido, Plato


def platos_por_id(ids):
    """{plato_id: Plato} de los que existen."""
    return {p.id: p for p in Plato.objects.filter(pk__in=ids)}


def reservar_porciones(plato_id, fecha, cantidad):
    """Reserva en una sola operacion atomica (ARTEFACTO.md, seccion 9). True si alcanzaban las porciones."""
    filas = DisponibilidadDiaria.objects.filter(
        plato_id=plato_id, fecha=fecha, porciones_totales__gte=F("porciones_reservadas") + cantidad,
    ).update(porciones_reservadas=F("porciones_reservadas") + cantidad)
    return filas == 1


def crear_pedido(cliente_id, creado_en, hora_recojo, modificaciones, pagado):
    return Pedido.objects.create(cliente_id=cliente_id, estado="pendiente", creado_en=creado_en,
                                 hora_recojo=hora_recojo, modificaciones=modificaciones,
                                 metodo_pago="qr", pagado=pagado)


def crear_detalle(pedido, plato, cantidad):
    """La linea guarda el precio vigente al comprar."""
    return DetallePedido.objects.create(pedido=pedido, plato=plato, cantidad=cantidad,
                                        precio_unitario=plato.precio)
