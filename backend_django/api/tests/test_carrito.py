"""HU-05: datos que el carrito pide al servidor."""
from datetime import datetime

from api import reglas
from api.models import Configuracion
from api.servicios.menu_servicio import ZONA, hora_minima_de_hoy

from .base import Base, CLAVE


class Carrito(Base):
    def test_rn_05_la_hora_minima_es_30_minutos_despues(self):
        """RN-05: recojo 30 minutos o mas despues de la compra."""
        ahora = datetime(2026, 12, 16, 12, 0, tzinfo=ZONA)
        self.assertEqual((reglas.hora_minima_recojo(ahora) - ahora).seconds, 30 * 60)
        self.assertEqual(hora_minima_de_hoy(ahora), "12:30")
        self.assertEqual(hora_minima_de_hoy(ahora.replace(second=10)), "12:31")

    def test_rn_05_sin_hora_disponible_al_final_del_dia(self):
        """RN-05: a las 23:45 ya no queda una hora de recojo para hoy."""
        self.assertIsNone(hora_minima_de_hoy(datetime(2026, 12, 16, 23, 45, tzinfo=ZONA)))

    def test_rn_02_el_menu_entrega_el_maximo_configurado(self):
        """RN-02: el maximo sale de configuracion, no de React."""
        Configuracion.objects.create(id=1, local_abierto=True, max_platos_pedido=7)
        token = self.post("/api/auth/login", {"email": "ana@ejemplo.com", "password": CLAVE}).json()["access_token"]
        datos = self.client.get("/api/menu", HTTP_AUTHORIZATION=f"Bearer {token}").json()
        self.assertEqual(datos["max_platos_pedido"], 7)
        self.assertIn("hora_minima_recojo", datos)
