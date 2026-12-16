"""Pedidos y sus lineas (HU-06). No hay columna `total`: se calcula (ARTEFACTO.md, seccion 9)."""
from django.db import models

from .menu import Plato
from .usuario import Usuario


class Pedido(models.Model):
    id = models.BigAutoField(primary_key=True)
    cliente = models.ForeignKey(Usuario, on_delete=models.DO_NOTHING, db_column="cliente_id", related_name="+")
    estado = models.CharField(max_length=20, default="pendiente")
    creado_en = models.DateTimeField()
    hora_recojo = models.DateTimeField()
    hora_salida = models.DateTimeField(null=True, blank=True)
    modificaciones = models.TextField(null=True, blank=True)
    metodo_pago = models.CharField(max_length=20, default="qr")
    pagado = models.BooleanField(default=False)

    class Meta:
        managed = False
        db_table = "pedido"


class DetallePedido(models.Model):
    id = models.BigAutoField(primary_key=True)
    pedido = models.ForeignKey(Pedido, on_delete=models.DO_NOTHING, db_column="pedido_id", related_name="+")
    plato = models.ForeignKey(Plato, on_delete=models.DO_NOTHING, db_column="plato_id", related_name="+")
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = "detalle_pedido"
