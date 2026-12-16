"""Abrir y cerrar el local (HU-10)."""
from django.db import transaction

from .. import reglas
from ..comun.errores import ApiError, LOCAL_YA_ABIERTO, LOCAL_YA_CERRADO
from ..repositorios import local_repositorio as local_repo, menu_repositorio as menu_repo


def ver_local():
    config = menu_repo.configuracion()
    return {
        "local_abierto": config is not None and config.local_abierto,
        "platos_deshabilitados": local_repo.platos_deshabilitados(),
        "sin_terminar": len(local_repo.ids_de_pedidos(reglas.ESTADOS_QUE_IMPIDEN_CERRAR)),
        "preparados": len(local_repo.ids_de_pedidos(["preparado"])),
    }


def abrir(usuario_id, confirmados):
    """`confirmados`: ids de los platos deshabilitados que se pidio habilitar al abrir."""
    with transaction.atomic():
        config = local_repo.bloquear_configuracion()
        if config.local_abierto:
            raise ApiError(422, *LOCAL_YA_ABIERTO)
        deshabilitados = [p["id"] for p in local_repo.platos_deshabilitados()]
        habilitar = reglas.platos_a_habilitar(deshabilitados, confirmados)  # RN-09
        local_repo.habilitar_platos(habilitar)
        local_repo.guardar_local(config, True)  # RN-13: desde ahora se aceptan pedidos
        local_repo.registrar(usuario_id, "abrir_local")
    return {"local_abierto": True, "habilitados": len(habilitar)}


def cerrar(usuario_id):
    with transaction.atomic():
        config = local_repo.bloquear_configuracion()
        if not config.local_abierto:
            raise ApiError(422, *LOCAL_YA_CERRADO)
        reglas.exigir_sin_pedidos_en_curso(local_repo.ids_de_pedidos(reglas.ESTADOS_QUE_IMPIDEN_CERRAR))  # RN-07
        preparados = local_repo.ids_de_pedidos(["preparado"])
        local_repo.cambiar_estado_de(preparados, reglas.ESTADO_AL_CERRAR)  # RN-08
        for pedido_id in preparados:
            local_repo.registrar(usuario_id, "cambio_estado", pedido_id, f"preparado->{reglas.ESTADO_AL_CERRAR}")
        local_repo.guardar_local(config, False)  # RN-13
        local_repo.registrar(usuario_id, "cerrar_local")
    return {"local_abierto": False, "no_recogidos": len(preparados)}
