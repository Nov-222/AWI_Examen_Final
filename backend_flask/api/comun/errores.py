"""Errores de la API: {"code": "...", "description": "..."} (ARTEFACTO.md, seccion 3). Mismos codigos que Django."""
class ApiError(Exception):
    def __init__(self, status, code, description):
        super().__init__(description)
        self.status, self.code, self.description = status, code, description


SESION_INVALIDA = ("AUTH-05", "La sesión no es válida o ya venció. Inicia sesión de nuevo.")
SIN_PERMISO = ("AUTH-06", "No tienes permiso para esta acción.")


def no_autorizado(par):
    return ApiError(401, par[0], par[1])


def formato_invalido(descripcion):
    return ApiError(400, "VAL-02", descripcion)
