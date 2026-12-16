"""Firma y verificacion de tokens JWT (HS256). Django es el unico que firma; Flask solo verifica."""
import uuid
from datetime import timedelta

import jwt
from django.conf import settings
from django.utils import timezone


class TokenInvalido(Exception):
    pass


_REQUERIDOS = ["exp", "iat", "sub", "iss"]


def crear_acceso(usuario_id, username, roles):
    ahora = timezone.now()
    payload = {
        "sub": str(usuario_id),
        "username": username,
        "roles": list(roles),
        "iat": ahora,
        "exp": ahora + timedelta(minutes=settings.JWT_EXPIRES_MINUTES),
        "iss": settings.JWT_ISSUER,
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def crear_refresco(usuario_id):
    """Devuelve (token, jti, vencimiento)."""
    ahora = timezone.now()
    jti = str(uuid.uuid4())
    vence = ahora + timedelta(hours=settings.JWT_REFRESH_HOURS)
    payload = {"sub": str(usuario_id), "typ": "refresh", "jti": jti, "iat": ahora, "exp": vence, "iss": settings.JWT_ISSUER}
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, jti, vence


def _decodificar(token):
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],  # lista blanca: nunca el alg que declara el token
            issuer=settings.JWT_ISSUER,
            options={"require": _REQUERIDOS},
        )
    except jwt.PyJWTError as e:
        raise TokenInvalido(str(e))


def verificar_acceso(token):
    datos = _decodificar(token)
    if datos.get("typ") == "refresh":
        raise TokenInvalido("Un token de refresco no sirve como token de acceso.")
    return datos


def verificar_refresco(token):
    datos = _decodificar(token)
    if datos.get("typ") != "refresh" or not datos.get("jti"):
        raise TokenInvalido("No es un token de refresco.")
    return datos
