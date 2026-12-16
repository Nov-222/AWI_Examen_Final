"""Menu, porciones del dia y configuracion del local."""
from django.db import models


class Plato(models.Model):
    id = models.SmallAutoField(primary_key=True)
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(null=True, blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    habilitado = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "plato"


class DisponibilidadDiaria(models.Model):
    plato = models.ForeignKey(Plato, on_delete=models.DO_NOTHING, db_column="plato_id", related_name="+")
    fecha = models.DateField()
    porciones_totales = models.IntegerField()
    porciones_reservadas = models.IntegerField(default=0)

    class Meta:
        managed = False
        db_table = "disponibilidad_diaria"
        constraints = [models.UniqueConstraint(fields=["plato", "fecha"], name="disponibilidad_plato_fecha_uniq")]


class Configuracion(models.Model):
    """Una sola fila (id = 1)."""
    id = models.IntegerField(primary_key=True)
    local_abierto = models.BooleanField(default=False)
    max_platos_pedido = models.IntegerField()

    class Meta:
        managed = False
        db_table = "configuracion"
