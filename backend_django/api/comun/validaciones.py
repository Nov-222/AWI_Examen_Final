"""Validacion de formato de lo que llega por la API. Las reglas de negocio van en servicios."""
import re

from .errores import ApiError

EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
TELEFONO = re.compile(r"^[67]\d{7}$")  # celular boliviano: 8 digitos que empiezan con 6 o 7
CLAVE_MINIMA = 8


def _error(mensaje):
    return ApiError(400, "VAL-02", mensaje)


def _texto(datos, campo, mensaje_obligatorio, maximo, obligatorio=True):
    valor = datos.get(campo)
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        if obligatorio:
            raise _error(mensaje_obligatorio)
        return None
    if not isinstance(valor, str):
        raise _error("Hay un dato con formato incorrecto.")
    valor = valor.strip()
    if len(valor) > maximo:
        raise _error(f"El texto de '{campo}' es demasiado largo (máximo {maximo} caracteres).")
    return valor


def _telefono(datos):
    bruto = _texto(datos, "telefono", "El teléfono es obligatorio.", 20)
    limpio = re.sub(r"[\s-]", "", bruto)
    if not TELEFONO.match(limpio):
        raise _error("Escribe un teléfono de 8 dígitos que empiece con 6 o 7.")
    return limpio


def validar_registro(datos):
    """Devuelve solo los campos permitidos: nadie puede enviar roles ni otros datos."""
    email = _texto(datos, "email", "El correo es obligatorio.", 120).lower()
    if not EMAIL.match(email):
        raise _error("Escribe un correo válido.")
    password = datos.get("password")
    if not isinstance(password, str) or not password:
        raise _error("La contraseña es obligatoria.")
    if len(password) < CLAVE_MINIMA:
        raise _error(f"La contraseña debe tener al menos {CLAVE_MINIMA} caracteres.")
    return {
        "nombre": _texto(datos, "nombre", "El nombre es obligatorio.", 60),
        "apellido_paterno": _texto(datos, "apellido_paterno", "El apellido paterno es obligatorio.", 60),
        "apellido_materno": _texto(datos, "apellido_materno", "", 60, obligatorio=False),
        "email": email,
        "telefono": _telefono(datos),
        "nit": _texto(datos, "nit", "", 20, obligatorio=False),
        "password": password,
    }


def validar_perfil(datos):
    return {
        "telefono": _telefono(datos),
        "apellido_paterno": _texto(datos, "apellido_paterno", "", 60, obligatorio=False),
    }
