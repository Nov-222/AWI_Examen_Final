"""Ingreso con Google o GitHub: inicio, retorno del proveedor y emision del codigo de un solo uso."""
import secrets
from datetime import timedelta

from django.conf import settings
from django.core import signing
from django.utils import timezone

from ..comun import errores
from ..integraciones import oauth_cliente
from ..repositorios import login_repositorio as login_repo, usuario_repositorio as usuario_repo

_STATE_SALT = "oauth-state"
_STATE_MAX_SEGUNDOS = 600


def _proveedor_valido(proveedor):
    if proveedor not in oauth_cliente.PROVEEDORES:
        raise errores.ApiError(404, "HTTP-404", "Proveedor no encontrado.")


def iniciar_oauth(proveedor):
    _proveedor_valido(proveedor)
    state = signing.dumps({"p": proveedor, "n": secrets.token_urlsafe(8)}, salt=_STATE_SALT)
    return oauth_cliente.url_autorizacion(proveedor, state)


def _usuario_desde_perfil(proveedor, perfil):
    """Identidad existente -> ese usuario. Correo existente -> se vincula. Si no, se crea un cliente."""
    usuario = login_repo.buscar_usuario_por_identidad(proveedor, perfil.id_proveedor)
    if usuario:
        return usuario
    if not perfil.email or not perfil.email_verificado:
        raise errores.no_autorizado(errores.OAUTH_FALLIDO)
    usuario = usuario_repo.buscar_por_email(perfil.email)
    if usuario is None:
        # telefono vacio = perfil incompleto; se pide en HU-02.
        usuario = usuario_repo.crear_cliente(
            perfil.nombre or perfil.email.split("@")[0], perfil.apellido, perfil.email, "")
    login_repo.vincular_identidad(usuario, proveedor, perfil.id_proveedor)
    return usuario


def completar_oauth(proveedor, codigo_proveedor, state):
    """Devuelve el codigo de un solo uso con el que React pedira el token."""
    _proveedor_valido(proveedor)
    try:
        datos_state = signing.loads(state, salt=_STATE_SALT, max_age=_STATE_MAX_SEGUNDOS)
    except signing.BadSignature:
        raise errores.no_autorizado(errores.OAUTH_FALLIDO)
    if datos_state.get("p") != proveedor:
        raise errores.no_autorizado(errores.OAUTH_FALLIDO)
    try:
        perfil = oauth_cliente.obtener_perfil(proveedor, codigo_proveedor)
    except oauth_cliente.OAuthError:
        raise errores.no_autorizado(errores.OAUTH_FALLIDO)
    usuario = _usuario_desde_perfil(proveedor, perfil)
    if not usuario.activo:
        raise errores.no_autorizado(errores.CREDENCIALES)
    codigo = secrets.token_urlsafe(32)
    login_repo.guardar_codigo(codigo, usuario.id, timezone.now() + timedelta(seconds=settings.CODIGO_OAUTH_SEGUNDOS))
    return codigo
