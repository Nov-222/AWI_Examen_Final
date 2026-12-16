"""Habilitar y deshabilitar platos (HU-11)."""
from ..comun.errores import ApiError, PLATO_NO_ENCONTRADO
from ..repositorios import plato_repositorio as plato_repo


def _datos(plato):
    return {"id": plato.id, "nombre": plato.nombre, "descripcion": plato.descripcion or "",
            "precio": f"{plato.precio:.2f}", "habilitado": plato.habilitado}


def listar(nombre, habilitado, pagina, tamano):
    platos, total = plato_repo.listar(nombre, habilitado, (pagina - 1) * tamano, tamano)
    return {"results": [_datos(p) for p in platos], "count": total, "page": pagina, "page_size": tamano}


def cambiar_habilitado(plato_id, habilitado):
    """Quien puede hacerlo (RN-03) se exige en la ruta. Repetir el mismo estado no es un error."""
    plato = plato_repo.buscar(plato_id)
    if plato is None:
        raise ApiError(404, *PLATO_NO_ENCONTRADO)
    # RN-04: desde aqui el menu y la compra tratan al plato segun este valor; los pedidos ya hechos no se tocan.
    plato_repo.guardar_habilitado(plato, habilitado)
    return _datos(plato_repo.buscar(plato_id))
