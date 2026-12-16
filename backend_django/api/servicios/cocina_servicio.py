"""Tablero de pedidos de cocina (HU-08). Solo lectura: el cambio de estado es de HU-09."""
from datetime import datetime, time, timedelta

from django.utils import timezone

from ..comun.errores import ApiError, PEDIDO_INEXISTENTE
from ..comun.pedidos import linea_a_diccionario, total_de, unidades_de
from ..repositorios import cocina_repositorio as cocina_repo
from ..repositorios import menu_repositorio as menu_repo
from .menu_servicio import ZONA

# El tablero muestra solo la jornada de hoy (ARTEFACTO.md, seccion 9: un dia calendario en La Paz segun
# `creado_en`). Aun asi, cada columna muestra un maximo y entrega el total real en `count`. Los activos salen
# por hora de recojo (lo que vence primero); los finalizados, los mas recientes.
LIMITE_ACTIVOS = 50
LIMITE_FINALIZADOS = 20
ORDEN_ACTIVOS = ("hora_recojo", "id")
ORDEN_FINALIZADOS = ("-creado_en", "-id")


def ahora():
    return timezone.now()


def _jornada():
    """(fecha de hoy en La Paz, inicio, fin): el fin es la medianoche siguiente y no se incluye."""
    hoy = ahora().astimezone(ZONA).date()
    inicio = datetime.combine(hoy, time.min, tzinfo=ZONA)
    return hoy, inicio, inicio + timedelta(days=1)


def _columnas():
    """(id, estados que agrupa, orden, limite). Se arma al llamar para leer los limites vigentes."""
    return (
        ("pendiente", ("pendiente",), ORDEN_ACTIVOS, LIMITE_ACTIVOS),
        ("en_preparacion", ("en_preparacion",), ORDEN_ACTIVOS, LIMITE_ACTIVOS),
        ("preparado", ("preparado",), ORDEN_ACTIVOS, LIMITE_ACTIVOS),
        ("finalizados", ("recogido", "no_recogido"), ORDEN_FINALIZADOS, LIMITE_FINALIZADOS),
    )


def _recojo(pedido):
    recojo = pedido.hora_recojo.astimezone(ZONA)  # se guarda en UTC y se muestra en La Paz
    return recojo.date().isoformat(), recojo.strftime("%H:%M")


def _tarjeta(pedido, lineas):
    fecha, hora = _recojo(pedido)
    return {
        "id": pedido.id,
        "estado": pedido.estado,
        "cliente": f"{pedido.cliente.nombre} {pedido.cliente.apellido_paterno}".strip(),
        "fecha_recojo": fecha,
        "hora_recojo": hora,
        "unidades": unidades_de(lineas),
        "total": f"{total_de(lineas):.2f}",
        "con_modificaciones": bool((pedido.modificaciones or "").strip()),  # se distingue en la columna
    }


def ver_tablero():
    """Las cuatro columnas de la jornada de hoy, cada una con `count` (total real) y `results` (los que se muestran)."""
    fecha, desde, hasta = _jornada()
    config = menu_repo.configuracion()
    elegidos = [(id_, cocina_repo.contar(estados, desde, hasta), cocina_repo.pedidos_en(estados, desde, hasta, orden, limite))
                for id_, estados, orden, limite in _columnas()]
    lineas = cocina_repo.lineas_de([p.id for _, _, pedidos in elegidos for p in pedidos])
    return {
        "fecha": fecha.isoformat(),
        "local_abierto": config is not None and config.local_abierto,
        "columnas": [
            {"id": id_, "count": total, "results": [_tarjeta(p, lineas.get(p.id, [])) for p in pedidos]}
            for id_, total, pedidos in elegidos
        ],
    }


def ver_pedido(pedido_id):
    """Detalle: cliente, telefono, platos, modificaciones, total y estado."""
    pedido = cocina_repo.buscar_pedido(pedido_id)
    if pedido is None:
        raise ApiError(404, *PEDIDO_INEXISTENTE)
    lineas = cocina_repo.lineas_de([pedido.id]).get(pedido.id, [])
    cliente = pedido.cliente
    fecha, hora = _recojo(pedido)
    return {
        "id": pedido.id,
        "estado": pedido.estado,
        "pagado": pedido.pagado,
        "creado_en": pedido.creado_en.astimezone(ZONA).isoformat(timespec="seconds"),
        "fecha_recojo": fecha,
        "hora_recojo": hora,
        "modificaciones": pedido.modificaciones or "",
        "total": f"{total_de(lineas):.2f}",
        "platos": [linea_a_diccionario(l) for l in lineas],
        "cliente": {
            "nombre": " ".join(p for p in (cliente.nombre, cliente.apellido_paterno, cliente.apellido_materno) if p),
            "telefono": cliente.telefono or "",
        },
    }
