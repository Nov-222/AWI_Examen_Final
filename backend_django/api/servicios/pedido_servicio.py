"""Finalizar la compra (HU-06)."""
from datetime import datetime, time
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from .. import reglas
from ..comun.errores import ApiError, PLATO_INEXISTENTE
from ..repositorios import menu_repositorio as menu_repo
from ..repositorios import pedido_repositorio as pedido_repo
from . import cuenta_servicio
from .menu_servicio import ZONA


def ahora():
    return timezone.now()


def _recojo_de_hoy(texto, local):
    """\"HH:MM\" de hoy, hora de La Paz."""
    hora, minuto = (int(n) for n in texto.split(":"))
    return datetime.combine(local.date(), time(hora, minuto), tzinfo=ZONA)


def crear_pedido(usuario_id, lineas, modificaciones, hora_recojo):
    """`lineas` es [(plato_id, cantidad)] con el formato ya validado en la ruta.
    Si se rompe una regla responde 422 con su codigo y no queda nada guardado ni reservado."""
    cuenta_servicio.exigir_perfil_completo(usuario_id)
    creado_en = ahora()
    local = creado_en.astimezone(ZONA)

    with transaction.atomic():  # las porciones se reservan en la misma transaccion que crea el pedido
        config = menu_repo.configuracion()
        reglas.exigir_local_abierto(config is not None and config.local_abierto)  # RN-13

        platos = pedido_repo.platos_por_id([plato_id for plato_id, _ in lineas])
        if any(plato_id not in platos for plato_id, _ in lineas):
            raise ApiError(404, *PLATO_INEXISTENTE)
        for plato_id, _ in lineas:
            reglas.exigir_plato_pedible(platos[plato_id])  # RN-04
        reglas.exigir_maximo_de_platos(sum(cantidad for _, cantidad in lineas), config.max_platos_pedido)  # RN-02

        recojo = _recojo_de_hoy(hora_recojo, local)
        reglas.exigir_hora_de_recojo(recojo, local)  # RN-05

        pedido = pedido_repo.crear_pedido(usuario_id, creado_en, recojo, modificaciones or None,
                                          pagado=True)  # el pago QR es simulado: se acepta y queda pagado
        detalle = []
        for plato_id, cantidad in lineas:
            plato = platos[plato_id]
            reglas.exigir_porciones(pedido_repo.reservar_porciones(plato_id, local.date(), cantidad), plato)  # RN-14
            pedido_repo.crear_detalle(pedido, plato, cantidad)
            detalle.append({"plato_id": plato.id, "nombre": plato.nombre, "cantidad": cantidad,
                            "precio_unitario": f"{plato.precio:.2f}", "subtotal": f"{plato.precio * cantidad:.2f}"})

    total = sum((platos[plato_id].precio * cantidad for plato_id, cantidad in lineas), Decimal(0))
    return {"id": pedido.id, "estado": pedido.estado, "pagado": pedido.pagado,
            "hora_recojo": hora_recojo, "modificaciones": modificaciones or "",
            "total": f"{total:.2f}", "platos": detalle}  # el total se calcula, no se guarda
