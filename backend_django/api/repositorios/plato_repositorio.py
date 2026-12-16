"""Consultas y escrituras para habilitar y deshabilitar platos (HU-11). Sin reglas de negocio."""
from ..models import Plato


def listar(nombre, habilitado, desde, cantidad):
    """Devuelve (platos de la pagina, total que cumple el filtro). `habilitado` es True, False o None (todos)."""
    consulta = Plato.objects.all()
    if nombre:
        consulta = consulta.filter(nombre__icontains=nombre)
    if habilitado is not None:
        consulta = consulta.filter(habilitado=habilitado)
    return list(consulta.order_by("nombre", "id")[desde:desde + cantidad]), consulta.count()


def buscar(plato_id):
    return Plato.objects.filter(pk=plato_id).first()


def guardar_habilitado(plato, habilitado):
    plato.habilitado = habilitado
    plato.save(update_fields=["habilitado"])
