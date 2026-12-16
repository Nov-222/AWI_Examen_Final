"""HU-06: finalizar la compra."""
import json
from datetime import datetime, time, timezone
from decimal import Decimal
from unittest.mock import patch

from api.models import Configuracion, DetallePedido, DisponibilidadDiaria, Pedido, Plato
from api.servicios.menu_servicio import ZONA, hoy

from .base import Base, CLAVE


class Pedidos(Base):
    def setUp(self):
        super().setUp()
        self.config = Configuracion.objects.create(id=1, local_abierto=True, max_platos_pedido=5)
        self.sopa = Plato.objects.create(nombre="Sopa de Mani", descripcion="Sopa", precio="30.00")
        self.pique = Plato.objects.create(nombre="Pique Macho", descripcion="Pique", precio="50.00")
        DisponibilidadDiaria.objects.create(plato=self.sopa, fecha=hoy(), porciones_totales=10, porciones_reservadas=3)
        DisponibilidadDiaria.objects.create(plato=self.pique, fecha=hoy(), porciones_totales=4)
        # Reloj fijo: hoy a las 12:00 en La Paz, para que las pruebas de RN-05 no dependan de la hora real.
        reloj = datetime.combine(hoy(), time(12, 0), tzinfo=ZONA).astimezone(timezone.utc)
        parche = patch("api.servicios.pedido_servicio.ahora", return_value=reloj)
        parche.start()
        self.addCleanup(parche.stop)

    def token(self, email="ana@ejemplo.com"):
        return self.post("/api/auth/login", {"email": email, "password": CLAVE}).json()["access_token"]

    def comprar(self, platos=None, hora="13:00", modificaciones="", email="ana@ejemplo.com", **extra):
        cuerpo = {"platos": [{"plato_id": self.sopa.id, "cantidad": 2}] if platos is None else platos,
                  "modificaciones": modificaciones, "hora_recojo": hora}
        cuerpo.update(extra)
        return self.client.post("/api/pedidos", json.dumps(cuerpo), content_type="application/json",
                                HTTP_AUTHORIZATION=f"Bearer {self.token(email)}")

    def reservadas(self, plato):
        return DisponibilidadDiaria.objects.get(plato=plato, fecha=hoy()).porciones_reservadas

    def test_la_compra_crea_un_pedido_pendiente_y_pagado(self):
        r = self.comprar([{"plato_id": self.sopa.id, "cantidad": 2}, {"plato_id": self.pique.id, "cantidad": 1}])
        self.assertEqual(r.status_code, 201)
        datos = r.json()
        self.assertEqual((datos["estado"], datos["pagado"], datos["total"], datos["hora_recojo"]),
                         ("pendiente", True, "110.00", "13:00"))
        pedido = Pedido.objects.get()
        self.assertEqual((pedido.cliente_id, pedido.estado, pedido.pagado, pedido.metodo_pago),
                         (self.cliente.id, "pendiente", True, "qr"))
        self.assertEqual(DetallePedido.objects.count(), 2)

    def test_las_porciones_se_reservan_y_la_linea_guarda_el_precio_vigente(self):
        self.comprar()
        self.assertEqual(self.reservadas(self.sopa), 5)
        Plato.objects.filter(pk=self.sopa.pk).update(precio="99.00")  # un cambio de precio posterior no altera la linea
        self.assertEqual(DetallePedido.objects.get().precio_unitario, Decimal("30.00"))

    def test_rn_13_con_el_local_cerrado_responde_422(self):
        """RN-13: no se aceptan pedidos con el local cerrado."""
        Configuracion.objects.update(local_abierto=False)
        r = self.comprar()
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-13"))
        self.assertEqual((Pedido.objects.count(), self.reservadas(self.sopa)), (0, 3))

    def test_rn_04_un_plato_deshabilitado_responde_422(self):
        """RN-04: un plato deshabilitado no se puede pedir."""
        Plato.objects.filter(pk=self.sopa.pk).update(habilitado=False)
        r = self.comprar()
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-04"))
        self.assertEqual(Pedido.objects.count(), 0)

    def test_rn_02_mas_platos_que_el_maximo_responde_422(self):
        """RN-02: el maximo de platos por pedido sale de configuracion."""
        r = self.comprar([{"plato_id": self.sopa.id, "cantidad": 6}])
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-02"))
        Configuracion.objects.update(max_platos_pedido=6)
        self.assertEqual(self.comprar([{"plato_id": self.sopa.id, "cantidad": 6}]).status_code, 201)

    def test_rn_05_rechaza_recojo_antes_de_30_minutos(self):
        """RN-05: la hora de recojo debe ser 30 minutos o mas despues de la compra (reloj fijo: 12:00)."""
        r = self.comprar(hora="12:29")
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-05"))
        self.assertEqual(Pedido.objects.count(), 0)
        self.assertEqual(self.comprar(hora="12:30").status_code, 201)

    def test_rn_14_sin_porciones_suficientes_responde_422_y_no_reserva_nada(self):
        """RN-14: si un plato falla, no queda nada reservado ni ningun pedido."""
        Configuracion.objects.update(max_platos_pedido=10)
        r = self.comprar([{"plato_id": self.sopa.id, "cantidad": 1}, {"plato_id": self.pique.id, "cantidad": 5}])
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-14"))
        self.assertEqual((Pedido.objects.count(), DetallePedido.objects.count()), (0, 0))
        self.assertEqual((self.reservadas(self.sopa), self.reservadas(self.pique)), (3, 0))

    def test_rn_14_se_puede_pedir_justo_lo_que_queda(self):
        """RN-14: con 4 porciones libres, pedir 4 se acepta y despues ya no queda ninguna."""
        self.assertEqual(self.comprar([{"plato_id": self.pique.id, "cantidad": 4}]).status_code, 201)
        r = self.comprar([{"plato_id": self.pique.id, "cantidad": 1}])
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-14"))

    def test_rn_01_las_modificaciones_se_guardan_al_crear_y_tienen_limite(self):
        """RN-01: las modificaciones se escriben al hacer el pedido, en un solo texto."""
        self.comprar(modificaciones="  Sin aji y poco arroz  ")
        self.assertEqual(Pedido.objects.get().modificaciones, "Sin aji y poco arroz")
        self.assertEqual(self.comprar(modificaciones="x" * 301).status_code, 400)

    def test_formato_invalido_responde_400(self):
        platos = [{"plato_id": self.sopa.id, "cantidad": 1}]
        casos = [
            {"platos": []},
            {"platos": "sopa"},
            {"platos": [{"plato_id": self.sopa.id, "cantidad": 0}]},
            {"platos": [{"plato_id": self.sopa.id, "cantidad": True}]},
            {"platos": [{"plato_id": "1", "cantidad": 1}]},
            {"platos": platos + platos},
            {"hora": "9:5"},
            {"hora": "24:00"},
            {"hora": ""},
        ]
        for caso in casos:
            hora = caso.pop("hora", "13:00")
            r = self.comprar(hora=hora, **caso)
            self.assertEqual((r.status_code, r.json()["code"]), (400, "VAL-02"), caso)
        self.assertEqual(Pedido.objects.count(), 0)

    def test_un_plato_inexistente_responde_404(self):
        r = self.comprar([{"plato_id": 999, "cantidad": 1}])
        self.assertEqual((r.status_code, r.json()["code"]), (404, "PED-01"))

    def test_sin_sesion_401_otro_rol_403_y_sin_telefono_403(self):
        cuerpo = json.dumps({"platos": [{"plato_id": self.sopa.id, "cantidad": 1}], "hora_recojo": "13:00"})
        self.assertEqual(self.client.post("/api/pedidos", cuerpo, content_type="application/json").status_code, 401)
        self.crear("fin@ejemplo.com", ["finanzas"])
        self.assertEqual(self.comprar(email="fin@ejemplo.com").status_code, 403)
        self.crear("sin@ejemplo.com", ["cliente"], telefono="")
        r = self.comprar(email="sin@ejemplo.com")
        self.assertEqual((r.status_code, r.json()["code"]), (403, "PERFIL-01"))
        self.assertEqual(Pedido.objects.count(), 0)

    def test_solo_acepta_post(self):
        r = self.client.get("/api/pedidos", HTTP_AUTHORIZATION=f"Bearer {self.token()}")
        self.assertEqual(r.status_code, 405)
