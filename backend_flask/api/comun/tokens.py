"""Verificacion de tokens JWT (HS256). Django es el unico que firma; Flask solo verifica (ARTEFACTO.md, seccion 6)."""
import jwt

from .. import config


class TokenInvalido(Exception):
    pass


_REQUERIDOS = ["exp", "iat", "sub", "iss"]


def verificar_acceso(token):
    try:
        datos = jwt.decode(
            token,
            config.JWT_SECRET_KEY,
            algorithms=[config.JWT_ALGORITHM],  # lista blanca: nunca el alg que declara el token
            issuer=config.JWT_ISSUER,
            options={"require": _REQUERIDOS},
        )
    except jwt.PyJWTError as e:
        raise TokenInvalido(str(e))
    if datos.get("typ") == "refresh":
        raise TokenInvalido("Un token de refresco no sirve como token de acceso.")
    return datos
