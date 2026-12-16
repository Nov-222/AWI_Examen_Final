"""Convierte los errores en la respuesta JSON de la API (mismo formato que Django)."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from .errores import ApiError

registro = logging.getLogger(__name__)


def registrar_errores(app):
    @app.errorhandler(ApiError)
    def _api(e):
        return jsonify({"code": e.code, "description": e.description}), e.status

    @app.errorhandler(HTTPException)
    def _http(e):
        descripciones = {404: "No existe.", 405: "Metodo no permitido."}
        return jsonify({"code": f"HTTP-{e.code}", "description": descripciones.get(e.code, e.name)}), e.code

    @app.errorhandler(Exception)
    def _inesperado(e):
        registro.exception("Error inesperado")
        return jsonify({"code": "HTTP-500", "description": "Ocurrió un error inesperado."}), 500
