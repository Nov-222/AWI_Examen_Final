"""Ingreso con correo y contrasena, emision de sesion, renovacion y canje del codigo de OAuth."""
from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password

from ..comun import errores, tokens
from ..repositorios import login_repositorio as login_repo, usuario_repositorio as usuario_repo

# Hash de relleno: se verifica igual cuando el correo no existe, para que no se note la diferencia.
_HASH_RELLENO = make_password("relleno-sin-uso")


def _datos_usuario(usuario, roles):
    return {
        "id": usuario.id,
        "nombre": usuario.nombre,
        "email": usuario.email,
        "roles": roles,
        # Quien entra por Google o GitHub sin telefono debe completarlo antes de usar el sistema (HU-02).
        "perfil_completo": bool(usuario.telefono),
    }


def _respuesta_acceso(usuario, roles):
    return {
        "access_token": tokens.crear_acceso(usuario.id, usuario.email, roles),
        "token_type": "Bearer",
        "expires_in": settings.JWT_EXPIRES_MINUTES * 60,
        "usuario": _datos_usuario(usuario, roles),
    }


def emitir_sesion(usuario):
    """Mismo tipo de token para los tres metodos de ingreso."""
    respuesta = _respuesta_acceso(usuario, usuario_repo.roles_de(usuario.id))
    refresco, jti, vence = tokens.crear_refresco(usuario.id)
    login_repo.guardar_refresco(jti, usuario.id, vence)
    respuesta["refresh_token"] = refresco
    return respuesta


def login_con_clave(email, clave):
    usuario = usuario_repo.buscar_por_email(email)
    hash_guardado = usuario.password_hash if usuario and usuario.password_hash else _HASH_RELLENO
    clave_ok = check_password(clave, hash_guardado)
    if usuario is None or not usuario.password_hash or not clave_ok or not usuario.activo:
        raise errores.no_autorizado(errores.CREDENCIALES)
    return emitir_sesion(usuario)


def renovar_acceso(refresco):
    try:
        datos = tokens.verificar_refresco(refresco)
    except tokens.TokenInvalido:
        raise errores.no_autorizado(errores.REFRESCO_INVALIDO)
    usuario = usuario_repo.buscar_por_id(int(datos["sub"])) if str(datos["sub"]).isdigit() else None
    if usuario is None or not usuario.activo or not login_repo.refresco_vigente(datos["jti"]):
        raise errores.no_autorizado(errores.REFRESCO_INVALIDO)
    return _respuesta_acceso(usuario, usuario_repo.roles_de(usuario.id))


def canjear_codigo(codigo):
    usuario_id = login_repo.consumir_codigo(codigo)
    usuario = usuario_repo.buscar_por_id(usuario_id) if usuario_id else None
    if usuario is None or not usuario.activo:
        raise errores.no_autorizado(errores.CODIGO_INVALIDO)
    return emitir_sesion(usuario)
