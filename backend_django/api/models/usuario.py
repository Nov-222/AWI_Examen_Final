"""Usuarios, roles e identidades de Google y GitHub."""
from django.db import models


class Rol(models.Model):
    id = models.SmallAutoField(primary_key=True)
    nombre = models.CharField(max_length=30, unique=True)

    class Meta:
        managed = False
        db_table = "rol"


class Usuario(models.Model):
    nombre = models.CharField(max_length=60)
    apellido_paterno = models.CharField(max_length=60)
    apellido_materno = models.CharField(max_length=60, null=True, blank=True)
    email = models.CharField(max_length=120, unique=True)
    telefono = models.CharField(max_length=20)
    nit = models.CharField(max_length=20, null=True, blank=True)
    password_hash = models.CharField(max_length=255, null=True, blank=True)
    es_habitual = models.BooleanField(default=False)
    activo = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "usuario"


class UsuarioRol(models.Model):
    pk = models.CompositePrimaryKey("usuario", "rol")
    usuario = models.ForeignKey(Usuario, on_delete=models.DO_NOTHING, db_column="usuario_id", related_name="+")
    rol = models.ForeignKey(Rol, on_delete=models.DO_NOTHING, db_column="rol_id", related_name="+")

    class Meta:
        managed = False
        db_table = "usuario_rol"


class Identidad(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.DO_NOTHING, db_column="usuario_id", related_name="+")
    proveedor = models.CharField(max_length=20)
    id_proveedor = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = "identidad"
        constraints = [models.UniqueConstraint(fields=["proveedor", "id_proveedor"], name="identidad_proveedor_uniq")]
