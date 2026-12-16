"""Sesiones de refresco y codigos de un solo uso."""
from django.db import models

from .usuario import Usuario


class TokenRefresco(models.Model):
    """Token de refresco emitido. Se invalida marcandolo revocado (cierre de sesion, HU-03)."""
    jti = models.CharField(max_length=36, primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.DO_NOTHING, db_column="usuario_id", related_name="+")
    expira_en = models.DateTimeField()
    revocado = models.BooleanField(default=False)

    class Meta:
        managed = False
        db_table = "token_refresco"


class CodigoOAuth(models.Model):
    """Codigo de un solo uso que React canjea por el token tras entrar con Google o GitHub."""
    codigo_hash = models.CharField(max_length=64, primary_key=True)  # SHA-256 del codigo; el codigo no se guarda
    usuario = models.ForeignKey(Usuario, on_delete=models.DO_NOTHING, db_column="usuario_id", related_name="+")
    expira_en = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "codigo_oauth"
