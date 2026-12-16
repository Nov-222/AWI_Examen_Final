"""Ayudas HTTP comunes a todas las rutas."""
import json
from functools import wraps

from django.http import JsonResponse

from .errores import ApiError


def metodo_y_errores(metodo):
    """Acepta un solo metodo HTTP y convierte ApiError en la respuesta JSON de error."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if request.method != metodo:
                return JsonResponse({"code": "HTTP-405", "description": "Metodo no permitido."}, status=405)
            try:
                return vista(request, *args, **kwargs)
            except ApiError as e:
                return JsonResponse({"code": e.code, "description": e.description}, status=e.status)
        return envoltura
    return decorador


def leer_json(request):
    try:
        datos = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        raise ApiError(400, "VAL-01", "El cuerpo debe ser JSON valido.")
    if not isinstance(datos, dict):
        raise ApiError(400, "VAL-01", "El cuerpo debe ser un objeto JSON.")
    return datos


def texto_obligatorio(datos, campo):
    valor = datos.get(campo)
    if not isinstance(valor, str) or not valor.strip():
        raise ApiError(400, "VAL-02", f"El campo '{campo}' es obligatorio.")
    return valor.strip() if campo != "password" else valor
