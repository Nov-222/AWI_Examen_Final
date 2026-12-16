"""Registrar las porciones del dia (HU-12)."""
from django.db import transaction

from .. import reglas
from ..comun.errores import ApiError, PLATO_NO_ENCONTRADO, PORCIONES_BAJO_RESERVADAS
from ..repositorios import local_repositorio as local_repo
from ..repositorios import plato_repositorio as plato_repo
from ..repositorios import porcion_repositorio as porcion_repo
from ..models import Configuracion
from .menu_servicio import hoy


def _datos(plato, fila):
    totales = fila.porciones_totales if fila else None
    reservadas = fila.porciones_reservadas if fila else 0
    return {"plato_id": plato.id, "nombre": plato.nombre, "habilitado": plato.habilitado,
            "porciones_totales": totales, "porciones_reservadas": reservadas,
            "porciones_disponibles": (totales or 0) - reservadas}


def listar(nombre, pagina, tamano):
    fecha = hoy()
    platos, total = plato_repo.listar(nombre, None, (pagina - 1) * tamano, tamano)
    filas = porcion_repo.del_dia([p.id for p in platos], fecha)
    return {"fecha": fecha.isoformat(), "local_abierto": Configuracion.objects.get(pk=1).local_abierto,
            "results": [_datos(p, filas.get(p.id)) for p in platos],
            "count": total, "page": pagina, "page_size": tamano}


def registrar(plato_id, totales):
    """Bloquea la configuracion: nadie abre el local ni registra a la vez hasta terminar."""
    with transaction.atomic():
        config = local_repo.bloquear_configuracion()
        reglas.exigir_local_cerrado_para_porciones(config.local_abierto)  # RN-15
        plato = plato_repo.buscar(plato_id)
        if plato is None:
            raise ApiError(404, *PLATO_NO_ENCONTRADO)
        fecha = hoy()
        fila = porcion_repo.bloquear(plato_id, fecha)
        if fila is None:
            fila = porcion_repo.crear(plato_id, fecha, totales)
        elif totales < fila.porciones_reservadas:
            raise ApiError(422, *PORCIONES_BAJO_RESERVADAS)
        else:
            porcion_repo.guardar_totales(fila, totales)
        return _datos(plato, fila)
