"""Consultas y escrituras de usuarios y roles. Sin reglas de negocio."""
from django.db import transaction

from ..models import Rol, Usuario, UsuarioRol


def buscar_por_email(email):
    return Usuario.objects.filter(email__iexact=email).first()


def buscar_por_id(usuario_id):
    return Usuario.objects.filter(pk=usuario_id).first()


def roles_de(usuario_id):
    return list(
        Rol.objects.filter(pk__in=UsuarioRol.objects.filter(usuario_id=usuario_id).values("rol_id"))
        .order_by("nombre")
        .values_list("nombre", flat=True)
    )


def crear_cliente(nombre, apellido_paterno, email, telefono):
    with transaction.atomic():
        usuario = Usuario.objects.create(
            nombre=nombre, apellido_paterno=apellido_paterno, email=email, telefono=telefono
        )
        UsuarioRol.objects.create(usuario=usuario, rol=Rol.objects.get(nombre="cliente"))
    return usuario
