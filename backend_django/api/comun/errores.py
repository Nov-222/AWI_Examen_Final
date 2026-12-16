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

# HU-02 y rutas con sesion
SESION_INVALIDA = ("AUTH-05", "La sesión no es válida o ya venció. Inicia sesión de nuevo.")
SIN_PERMISO = ("AUTH-06", "No tienes permiso para esta acción.")
CORREO_REPETIDO = ("REG-01", "Ya existe una cuenta con ese correo. Inicia sesión o usa otro correo.")
PERFIL_INCOMPLETO = ("PERFIL-01", "Completa tu teléfono para poder usar el sistema.")

# HU-06 (las reglas RN-xx responden con su propio codigo, definido en reglas.py)
PLATO_INEXISTENTE = ("PED-01", "Uno de los platos del pedido ya no existe. Quítalo del carrito.")

# HU-07
PEDIDO_AJENO = ("PED-02", "Este pedido no es tuyo.")
PEDIDO_INEXISTENTE = ("PED-03", "El pedido no existe.")

# HU-09
TRANSICION_INVALIDA = ("PED-04", "El pedido no puede pasar a ese estado. Revisa su estado actual.")

# HU-11
PLATO_NO_ENCONTRADO = ("PLATO-01", "El plato no existe.")

# HU-10
LOCAL_YA_ABIERTO = ("LOC-01", "El local ya está abierto.")
LOCAL_YA_CERRADO = ("LOC-02", "El local ya está cerrado.")

# HU-12
PORCIONES_BAJO_RESERVADAS = ("POR-01", "Las porciones totales no pueden ser menos que las ya reservadas.")
