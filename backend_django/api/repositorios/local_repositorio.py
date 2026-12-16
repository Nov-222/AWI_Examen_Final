"""Consultas y escrituras para abrir y cerrar el local (HU-10). Sin reglas de negocio."""
from ..models import Auditoria, Configuracion, Pedido, Plato


def bloquear_configuracion():
    """La fila unica, bloqueada hasta que termine la transaccion (dos personas no abren o cierran a la vez)."""
    return Configuracion.objects.select_for_update().get(pk=1)


def guardar_local(config, abierto):
    config.local_abierto = abierto
    config.save(update_fields=["local_abierto"])


def ids_de_pedidos(estados):
    """De todos los dias, no solo de hoy: un pedido atrasado tambien cuenta."""
    return list(Pedido.objects.filter(estado__in=estados).order_by("id").values_list("id", flat=True))


def cambiar_estado_de(pedido_ids, estado):
    Pedido.objects.filter(pk__in=pedido_ids).update(estado=estado)


def platos_deshabilitados():
    return list(Plato.objects.filter(habilitado=False).order_by("nombre").values("id", "nombre"))


def habilitar_platos(plato_ids):
    Plato.objects.filter(pk__in=plato_ids).update(habilitado=True)


def registrar(usuario_id, accion, pedido_id=None, motivo=None):
    Auditoria.objects.create(usuario_id=usuario_id, accion=accion, pedido_id=pedido_id, motivo=motivo)
