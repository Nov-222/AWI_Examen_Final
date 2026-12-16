"""Errores de la API: {"code": "...", "description": "..."} (ARTEFACTO.md, seccion 2).
Cada HU agrega aqui sus propios mensajes."""
class ApiError(Exception):
    def __init__(self, status, code, description):
        super().__init__(description)
        self.status, self.code, self.description = status, code, description


CREDENCIALES = ("AUTH-01", "Credenciales incorrectas o usuario inactivo.")
REFRESCO_INVALIDO = ("AUTH-02", "El token de refresco no es valido o ya vencio. Inicia sesion de nuevo.")
CODIGO_INVALIDO = ("AUTH-03", "El codigo de acceso no es valido o ya fue usado.")
OAUTH_FALLIDO = ("AUTH-04", "No se pudo ingresar con el proveedor. Intenta de nuevo.")


def no_autorizado(par):
    return ApiError(401, par[0], par[1])
