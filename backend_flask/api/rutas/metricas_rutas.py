"""Ruta de las metricas (HU-18). Aqui solo se valida el token, el rol y el formato; el servicio hace el resto.
Solo hay GET y solo entra el administrador (cualquier otro metodo responde 405)."""
from flask import Blueprint, jsonify

from ..comun.autenticacion import requiere_sesion
from ..comun.errores import formato_invalido
from ..servicios import metricas_servicio
from .historial_rutas import _fecha  # misma validacion de fechas que el historial general

blueprint = Blueprint("metricas", __name__)

ROLES = ["administrador"]


@blueprint.get("/api/finanzas/metricas")
@requiere_sesion(roles=ROLES)
def ver_metricas():
    fecha, desde, hasta = _fecha("fecha"), _fecha("desde"), _fecha("hasta")
    if fecha and (desde or hasta):
        raise formato_invalido("Usa 'fecha' para un solo día, o 'desde' y 'hasta' para un rango, pero no ambos.")
    if desde and hasta and desde > hasta:
        raise formato_invalido("La fecha 'desde' no puede ser posterior a 'hasta'.")
    return jsonify(metricas_servicio.calcular(fecha, desde, hasta))
