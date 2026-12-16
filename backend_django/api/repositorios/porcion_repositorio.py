"""Consultas y escrituras de las porciones del dia (HU-12). Sin reglas de negocio."""
from ..models import DisponibilidadDiaria


def del_dia(plato_ids, fecha):
    filas = DisponibilidadDiaria.objects.filter(plato_id__in=plato_ids, fecha=fecha)
    return {f.plato_id: f for f in filas}


def bloquear(plato_id, fecha):
    return DisponibilidadDiaria.objects.select_for_update().filter(plato_id=plato_id, fecha=fecha).first()


def crear(plato_id, fecha, totales):
    return DisponibilidadDiaria.objects.create(plato_id=plato_id, fecha=fecha, porciones_totales=totales)


def guardar_totales(fila, totales):
    fila.porciones_totales = totales
    fila.save(update_fields=["porciones_totales"])
