"""Ruta del historial general (HU-13). Aqui solo se valida el token, el rol y el formato; el servicio hace el resto.
Solo hay GET: Flask no modifica pedidos (cualquier otro metodo responde 405)."""
import re
from datetime import date

from flask import Blueprint, jsonify, request

from ..comun.autenticacion import requiere_sesion
from ..comun.errores import formato_invalido
from ..servicios import historial_servicio

blueprint = Blueprint("historial", __name__)

ROLES = ["finanzas", "administrador"]
ORDENES = ("creado_en", "-creado_en", "total", "-total", "cliente", "-cliente", "estado", "-estado")
ESTADOS = ("pendiente", "en_preparacion", "preparado", "recogido", "no_recogido", "reembolsado")
_FORMATO_FECHA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _entero(campo, defecto, maximo):
    texto = request.args.get(campo, str(defecto))
    if not (texto.isascii() and texto.isdigit() and len(texto) <= 6 and 1 <= int(texto) <= maximo):
        raise formato_invalido(f"El campo '{campo}' debe ser un número entre 1 y {maximo}.")
    return int(texto)


def _fecha(campo):
    texto = request.args.get(campo, "")
    if texto == "":
        return None
    try:
        if not _FORMATO_FECHA.fullmatch(texto):
            raise ValueError
        dia = date.fromisoformat(texto)
        if not 1900 <= dia.year <= 2200:
            raise ValueError
    except ValueError:
        raise formato_invalido(f"El campo '{campo}' debe ser una fecha válida con el formato AAAA-MM-DD.")
    return dia


@blueprint.get("/api/finanzas/pedidos")
@requiere_sesion(roles=ROLES)
def listar_pedidos():
    fecha, desde, hasta = _fecha("fecha"), _fecha("desde"), _fecha("hasta")
    if fecha and (desde or hasta):
        raise formato_invalido("Usa 'fecha' para un solo día, o 'desde' y 'hasta' para un rango, pero no ambos.")
    if desde and hasta and desde > hasta:
        raise formato_invalido("La fecha 'desde' no puede ser posterior a 'hasta'.")
    ordering = request.args.get("ordering", "-creado_en")
    if ordering not in ORDENES:
        raise formato_invalido(f"El orden debe ser uno de: {', '.join(ORDENES)}.")
    estado = request.args.get("estado", "")
    if estado and estado not in ESTADOS:
        raise formato_invalido("El estado no es válido.")
    return jsonify(historial_servicio.listar_pedidos(
        fecha, desde, hasta, estado, ordering, _entero("page", 1, 100000), _entero("page_size", 20, 100)))
