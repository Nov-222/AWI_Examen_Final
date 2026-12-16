"""Historial general de pedidos (HU-13). Solo lectura: Flask no modifica pedidos."""
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

from ..repositorios import historial_repositorio as historial_repo

ZONA = ZoneInfo("America/La_Paz")  # la jornada y lo que se muestra van en hora de La Paz; en la base, UTC


def _inicio_del_dia(dia):
    return datetime.combine(dia, time.min, tzinfo=ZONA)


def _a_diccionario(fila):
    return {
        "id": fila["id"],
        "creado_en": fila["creado_en"].astimezone(ZONA).isoformat(timespec="seconds"),
        "cliente": " ".join(p for p in (fila["nombre"], fila["apellido_paterno"], fila["apellido_materno"]) if p),
        "estado": fila["estado"],
        "total": f"{fila['total']:.2f}",  # el total no se guarda: sale de cantidad x precio_unitario de cada linea
    }


def listar_pedidos(fecha, desde, hasta, estado, ordering, page, page_size):
    """Pedidos de todos los clientes. Los filtros de fecha son dias de La Paz: `fecha` es un solo dia y
    `desde`/`hasta` un rango que incluye ambos extremos."""
    if fecha is not None:
        desde = hasta = fecha
    inicio = _inicio_del_dia(desde) if desde else None
    fin = _inicio_del_dia(hasta + timedelta(days=1)) if hasta else None  # medianoche siguiente, sin incluir
    filas, total = historial_repo.listar_pedidos(
        inicio, fin, estado, ordering.lstrip("-"), ordering.startswith("-"), page_size, (page - 1) * page_size)
    return {"results": [_a_diccionario(f) for f in filas], "count": total, "page": page, "page_size": page_size}
