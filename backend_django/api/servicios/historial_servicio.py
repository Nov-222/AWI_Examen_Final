"""Historial de compras del cliente (HU-07). Solo lectura: el total se calcula, no se guarda."""
from decimal import Decimal

from ..comun.errores import ApiError, PEDIDO_AJENO, PEDIDO_INEXISTENTE
from ..repositorios import historial_repositorio as historial_repo
from . import cuenta_servicio
from .menu_servicio import ZONA


def _a_diccionario(pedido, lineas):
    """El total sale de cantidad x precio_unitario de cada linea (ARTEFACTO.md, seccion 9)."""
    total = sum((l.precio_unitario * l.cantidad for l in lineas), Decimal(0))
    creado = pedido.creado_en.astimezone(ZONA)       # se guarda en UTC y se muestra en La Paz
    recojo = pedido.hora_recojo.astimezone(ZONA)
    return {
        "id": pedido.id,
        "estado": pedido.estado,
        "pagado": pedido.pagado,
        "creado_en": creado.isoformat(timespec="seconds"),
        "fecha_recojo": recojo.date().isoformat(),
        "hora_recojo": recojo.strftime("%H:%M"),
        "modificaciones": pedido.modificaciones or "",
        "total": f"{total:.2f}",
        "platos": [{"plato_id": l.plato_id, "nombre": l.plato.nombre, "cantidad": l.cantidad,
                    "precio_unitario": f"{l.precio_unitario:.2f}",
                    "subtotal": f"{l.precio_unitario * l.cantidad:.2f}"} for l in lineas],
    }


def listar_mis_pedidos(usuario_id, estado, orden, pagina, tamano):
    """Solo los pedidos del cliente autenticado: el filtro por `cliente_id` es lo primero de la consulta."""
    cuenta_servicio.exigir_perfil_completo(usuario_id)
    pedidos, total = historial_repo.pedidos_de_cliente(usuario_id, estado, orden, (pagina - 1) * tamano, tamano)
    lineas = historial_repo.lineas_de([p.id for p in pedidos])
    return {"results": [_a_diccionario(p, lineas.get(p.id, [])) for p in pedidos],
            "count": total, "page": pagina, "page_size": tamano}


def ver_pedido(usuario_id, pedido_id):
    """Un pedido propio. Si es de otro cliente responde 403 (PED-02); si no existe, 404 (PED-03)."""
    cuenta_servicio.exigir_perfil_completo(usuario_id)
    pedido = historial_repo.buscar_pedido(pedido_id)
    if pedido is None:
        raise ApiError(404, *PEDIDO_INEXISTENTE)
    if pedido.cliente_id != usuario_id:
        raise ApiError(403, *PEDIDO_AJENO)
    return _a_diccionario(pedido, historial_repo.lineas_de([pedido.id]).get(pedido.id, []))
