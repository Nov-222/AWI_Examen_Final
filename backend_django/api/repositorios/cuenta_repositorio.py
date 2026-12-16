"""Consultas y escrituras de la cuenta del cliente. Sin reglas de negocio."""
from django.db import transaction

from ..models import Rol, Usuario, UsuarioRol


def existe_email(email):
    return Usuario.objects.filter(email__iexact=email).exists()


def crear_cliente_con_clave(datos, password_hash):
    with transaction.atomic():
        usuario = Usuario.objects.create(
            nombre=datos["nombre"], apellido_paterno=datos["apellido_paterno"],
            apellido_materno=datos["apellido_materno"], email=datos["email"],
            telefono=datos["telefono"], nit=datos["nit"], password_hash=password_hash,
        )
        UsuarioRol.objects.create(usuario=usuario, rol=Rol.objects.get(nombre="cliente"))
    return usuario


def actualizar_perfil(usuario_id, **campos):
    Usuario.objects.filter(pk=usuario_id).update(**campos)
