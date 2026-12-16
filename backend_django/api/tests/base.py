"""Ayudas comunes de las pruebas."""
import json

import jwt
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.test import TestCase

from api.models import Rol, Usuario, UsuarioRol

CLAVE = "Clave-segura-123"


def verificar_como_flask(token):
    """Lo que hara Flask: solo verifica, con la misma clave, emisor y lista blanca de algoritmos."""
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=["HS256"], issuer=settings.JWT_ISSUER,
                      options={"require": ["exp", "iat", "sub", "iss"]})


class Base(TestCase):
    def setUp(self):
        for nombre in ("cliente", "cocina", "finanzas", "administrador"):
            Rol.objects.create(nombre=nombre)
        self.cliente = self.crear("ana@ejemplo.com", ["cliente"])

    def crear(self, email, roles, clave=CLAVE, activo=True, telefono="70000000"):
        u = Usuario.objects.create(nombre="Ana", apellido_paterno="Perez", email=email, telefono=telefono,
                                   password_hash=make_password(clave) if clave else None, activo=activo)
        for r in roles:
            UsuarioRol.objects.create(usuario=u, rol=Rol.objects.get(nombre=r))
        return u

    def post(self, ruta, datos):
        return self.client.post(ruta, json.dumps(datos), content_type="application/json")
