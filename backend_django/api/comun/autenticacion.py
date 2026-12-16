"""Valida el token y el rol de una ruta (ARTEFACTO.md, seccion 6). Las rutas lo usan; los servicios no."""
from functools import wraps

from . import errores, tokens


def requiere_sesion(roles=None):
    """Exige un token de acceso valido y, si se indican `roles`, que tenga alguno de ellos.
    Deja en la peticion `usuario_id` y `roles`. Va debajo de @metodo_y_errores."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            cabecera = request.headers.get("Authorization", "")
            if not cabecera.startswith("Bearer "):
                raise errores.no_autorizado(errores.SESION_INVALIDA)
            try:
                datos = tokens.verificar_acceso(cabecera[7:])
            except tokens.TokenInvalido:
                raise errores.no_autorizado(errores.SESION_INVALIDA)
            if not str(datos["sub"]).isdigit():
                raise errores.no_autorizado(errores.SESION_INVALIDA)
            if roles and not set(roles) & set(datos.get("roles", [])):
                raise errores.ApiError(403, *errores.SIN_PERMISO)
            request.usuario_id = int(datos["sub"])
            request.roles = datos.get("roles", [])
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador
