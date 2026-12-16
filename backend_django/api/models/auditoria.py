"""Auditoria: quien hizo cada cambio y cuando (HU-09 en adelante)."""
from django.db import models
from django.utils import timezone

from .pedido import Pedido
from .usuario import Usuario


class Auditoria(models.Model):
    id = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.DO_NOTHING, db_column="usuario_id", related_name="+")
    pedido = models.ForeignKey(Pedido, on_delete=models.DO_NOTHING, db_column="pedido_id", related_name="+",
                               null=True, blank=True)
    accion = models.CharField(max_length=30)
    motivo = models.TextField(null=True, blank=True)
    monto = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    fecha = models.DateTimeField(default=timezone.now)

    class Meta:
        managed = False
        db_table = "auditoria"
