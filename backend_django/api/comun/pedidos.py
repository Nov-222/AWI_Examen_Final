"""Calculos y formato de pedidos que comparten las vistas de cocina (HU-08 en adelante). Sin consultas ni reglas."""
from decimal import Decimal


def total_de(lineas):
    """El total no se guarda: sale de cantidad x precio_unitario de cada linea (ARTEFACTO.md, seccion 9)."""
    return sum((l.precio_unitario * l.cantidad for l in lineas), Decimal(0))


def unidades_de(lineas):
    return sum(l.cantidad for l in lineas)


def linea_a_diccionario(linea):
    return {"plato_id": linea.plato_id, "nombre": linea.plato.nombre, "cantidad": linea.cantidad,
            "precio_unitario": f"{linea.precio_unitario:.2f}",
            "subtotal": f"{linea.precio_unitario * linea.cantidad:.2f}"}
