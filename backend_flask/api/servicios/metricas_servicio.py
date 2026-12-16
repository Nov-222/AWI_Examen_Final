"""Metricas del negocio (HU-18). Solo lectura: Flask no modifica nada."""
from datetime import timedelta

from ..repositorios import metricas_repositorio as metricas_repo
from .historial_servicio import _inicio_del_dia  # mismo criterio de jornada: dia calendario de La Paz


def _plato(fila):
    return {"id": fila["id"], "nombre": fila["nombre"], "cantidad": int(fila["cantidad"])}


def elegir_extremos(platos):
    """(mas vendido, menos vendido). Si hay empate gana el nombre que va primero en el alfabeto, para que el
    resultado sea siempre el mismo. Sin ventas en el periodo no hay mas ni menos vendido: (None, None)."""
    if not platos or sum(p["cantidad"] for p in platos) == 0:
        return None, None
    mas = min(platos, key=lambda p: (-p["cantidad"], p["nombre"]))
    menos = min(platos, key=lambda p: (p["cantidad"], p["nombre"]))
    return mas, menos


def calcular(fecha, desde, hasta):
    """Ingresos y platos vendidos de un periodo. `fecha` es un solo dia de La Paz; `desde`/`hasta`, un rango con
    ambos extremos incluidos; sin filtro, todo el historial."""
    if fecha is not None:
        desde = hasta = fecha
    inicio = _inicio_del_dia(desde) if desde else None
    fin = _inicio_del_dia(hasta + timedelta(days=1)) if hasta else None  # medianoche siguiente, sin incluir
    ventas, reembolsos, filas = metricas_repo.leer_metricas(inicio, fin)
    platos = [_plato(f) for f in filas]
    mas, menos = elegir_extremos(platos)
    return {
        "ingresos": f"{ventas - reembolsos:.2f}",  # pedidos no reembolsados menos reembolsos parciales
        "total_platos_vendidos": sum(p["cantidad"] for p in platos),
        "plato_mas_vendido": mas,
        "plato_menos_vendido": menos,
        "platos": platos,
    }
