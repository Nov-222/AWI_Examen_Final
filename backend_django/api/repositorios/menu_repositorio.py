"""Consultas del menu. Sin reglas de negocio."""
from ..models import Configuracion, DisponibilidadDiaria, Plato


def listar_platos(nombre, orden, desde, cantidad):
    """Devuelve (platos de la pagina, total que cumple el filtro)."""
    consulta = Plato.objects.all()
    if nombre:
        consulta = consulta.filter(nombre__icontains=nombre)
    return list(consulta.order_by(orden, "id")[desde:desde + cantidad]), consulta.count()


def porciones_disponibles(plato_ids, fecha):
    """{plato_id: porciones libres}. Un plato sin fila ese dia no aparece."""
    filas = DisponibilidadDiaria.objects.filter(fecha=fecha, plato_id__in=plato_ids)
    return {f.plato_id: f.porciones_totales - f.porciones_reservadas for f in filas}


def configuracion():
    """La unica fila de configuracion, o None."""
    return Configuracion.objects.filter(pk=1).first()
