"""Registro del cliente y perfil de su cuenta (HU-02)."""
from django.contrib.auth.hashers import make_password
from django.db import IntegrityError

from ..comun import errores
from ..comun.perfil import datos_usuario, perfil_completo
from ..repositorios import cuenta_repositorio as cuenta_repo, usuario_repositorio as usuario_repo
from . import login_servicio


def registrar_cliente(datos):
    """Crea un usuario con el rol cliente y lo deja con la sesion iniciada. El rol no viene del cliente."""
    if cuenta_repo.existe_email(datos["email"]):
        raise errores.ApiError(409, *errores.CORREO_REPETIDO)
    try:
        usuario = cuenta_repo.crear_cliente_con_clave(datos, make_password(datos["password"]))
    except IntegrityError:  # dos registros a la vez con el mismo correo
        raise errores.ApiError(409, *errores.CORREO_REPETIDO)
    return login_servicio.emitir_sesion(usuario)


def completar_perfil(usuario_id, datos):
    """Guarda el telefono (y el apellido paterno si el proveedor no lo dio) de la cuenta del propio usuario."""
    usuario = usuario_repo.buscar_por_id(usuario_id)
    if usuario is None or not usuario.activo:
        raise errores.no_autorizado(errores.SESION_INVALIDA)
    campos = {"telefono": datos["telefono"]}
    if not usuario.apellido_paterno:
        if not datos["apellido_paterno"]:
            raise errores.ApiError(400, "VAL-02", "El apellido paterno es obligatorio.")
        campos["apellido_paterno"] = datos["apellido_paterno"]
    cuenta_repo.actualizar_perfil(usuario.id, **campos)
    usuario = usuario_repo.buscar_por_id(usuario_id)
    return {"usuario": datos_usuario(usuario, usuario_repo.roles_de(usuario.id))}


def exigir_perfil_completo(usuario_id):
    """Para los servicios de pedidos (HU-04 en adelante): sin telefono no se usa el sistema, aunque se llame a la API directo."""
    usuario = usuario_repo.buscar_por_id(usuario_id)
    if usuario is None or not perfil_completo(usuario):
        raise errores.ApiError(403, *errores.PERFIL_INCOMPLETO)
