"""HU-12: registrar las porciones del dia."""
import json

from api.models import Configuracion, DisponibilidadDiaria, Plato
from api.servicios.menu_servicio import hoy

from .base import Base, CLAVE


class Porciones(Base):
    def setUp(self):
        super().setUp()
        Configuracion.objects.create(id=1, local_abierto=False, max_platos_pedido=10)
        self.crear("coci@ejemplo.com", ["cocina"])
        self.sopa = Plato.objects.create(nombre="Sopa de Mani", precio="30.00")

    def auth(self, email):
        r = self.post("/api/auth/login", {"email": email, "password": CLAVE})
        return {"HTTP_AUTHORIZATION": f"Bearer {r.json()['access_token']}"}

    def registrar(self, totales, email="coci@ejemplo.com", plato_id=None):
        return self.client.patch(f"/api/cocina/porciones/{plato_id or self.sopa.id}",
                                 json.dumps({"porciones_totales": totales}),
                                 content_type="application/json", **self.auth(email))

    def test_hay_una_sola_fila_por_plato_y_fecha(self):
        self.assertEqual(self.registrar(10).status_code, 200)
        r = self.registrar(15)
        self.assertEqual((r.status_code, r.json()["porciones_disponibles"]), (200, 15))
        self.assertEqual(DisponibilidadDiaria.objects.filter(plato=self.sopa, fecha=hoy()).count(), 1)

    def test_rn_15_con_el_local_abierto_responde_422(self):
        """RN-15: las porciones solo se cambian con el local cerrado."""
        Configuracion.objects.update(local_abierto=True)
        r = self.registrar(10)
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-15"))
        self.assertEqual(DisponibilidadDiaria.objects.count(), 0)

    def test_no_pueden_ser_menos_que_las_reservadas(self):
        DisponibilidadDiaria.objects.create(plato=self.sopa, fecha=hoy(), porciones_totales=10,
                                            porciones_reservadas=4)
        r = self.registrar(3)
        self.assertEqual((r.status_code, r.json()["code"]), (422, "POR-01"))
        self.assertEqual(self.registrar(4).json()["porciones_disponibles"], 0)

    def test_lista_los_platos_con_o_sin_porciones(self):
        datos = self.client.get("/api/cocina/porciones", **self.auth("coci@ejemplo.com")).json()
        self.assertEqual((datos["count"], datos["local_abierto"], datos["results"][0]["porciones_totales"]),
                         (1, False, None))

    def test_otros_roles_reciben_403_y_sin_sesion_401(self):
        self.assertEqual(self.registrar(5, email="ana@ejemplo.com").status_code, 403)
        self.assertEqual(self.client.get("/api/cocina/porciones").status_code, 401)

    def test_datos_invalidos(self):
        for valor in (-1, 1.5, "5", True, None, 10001):
            self.assertEqual(self.registrar(valor).status_code, 400, valor)
        self.assertEqual(self.registrar(5, plato_id=999).status_code, 404)
