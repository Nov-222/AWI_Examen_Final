"""Ver la cuenta propia y cerrar sesion (HU-03)."""
from ..comun import errores, tokens
from ..comun.perfil import datos_usuario
from ..repositorios import login_repositorio as login_repo, usuario_repositorio as usuario_repo


def ver_cuenta(usuario_id):
    """Datos del usuario del token. Nunca incluye la clave ni su hash."""
    usuario = usuario_repo.buscar_por_id(usuario_id)
    if usuario is None or not usuario.activo:
        raise errores.no_autorizado(errores.SESION_INVALIDA)
    datos = datos_usuario(usuario, usuario_repo.roles_de(usuario.id))
    datos.update(apellido_materno=usuario.apellido_materno, telefono=usuario.telefono, nit=usuario.nit)
    return {"usuario": datos}


def cerrar_sesion(refresco):
    """Invalida el token de refresco. Repetirlo no es un error."""
    try:
        datos = tokens.verificar_refresco(refresco)
    except tokens.TokenInvalido:
        raise errores.no_autorizado(errores.REFRESCO_INVALIDO)
    login_repo.revocar_refresco(datos["jti"])
