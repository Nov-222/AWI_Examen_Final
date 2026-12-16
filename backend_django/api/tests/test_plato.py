"""HU-11: habilitar y deshabilitar platos."""
import json
from datetime import datetime, time, timedelta, timezone as zona
from unittest.mock import patch

from django.utils import timezone

from api.models import Configuracion, DetallePedido, DisponibilidadDiaria, Pedido, Plato
from api.servicios.menu_servicio import ZONA, hoy

from .base import Base, CLAVE


class Platos(Base):
    def setUp(self):
        super().setUp()
        Configuracion.objects.create(id=1, local_abierto=True, max_platos_pedido=10)
        self.cocinero = self.crear("coci@ejemplo.com", ["cocina"])
        self.admin = self.crear("admin@ejemplo.com", ["administrador"])  # solo administrador, sin el rol cocina
        self.sopa = Plato.objects.create(nombre="Sopa de Mani", descripcion="Sopa", precio="30.00")
        self.pique = Plato.objects.create(nombre="Pique Macho", descripcion="Pique", precio="50.00")
        self.jugo = Plato.objects.create(nombre="Jugo de Piña", descripcion="Jugo", precio="10.00", habilitado=False)
        for plato in (self.sopa, self.pique):
            DisponibilidadDiaria.objects.create(plato=plato, fecha=hoy(), porciones_totales=10)
        # Reloj fijo (hoy a las 12:00 en La Paz) para poder comprar sin depender de la hora real.
        reloj = datetime.combine(hoy(), time(12, 0), tzinfo=ZONA).astimezone(zona.utc)
        parche = patch("api.servicios.pedido_servicio.ahora", return_value=reloj)
        parche.start()
        self.addCleanup(parche.stop)

    def token(self, email):
        return self.post("/api/auth/login", {"email": email, "password": CLAVE}).json()["access_token"]

    def enviar(self, plato_id, cuerpo, email="coci@ejemplo.com"):
        return self.client.patch(f"/api/cocina/platos/{plato_id}", json.dumps(cuerpo), content_type="application/json",
                                 HTTP_AUTHORIZATION=f"Bearer {self.token(email)}")

    def cambiar(self, plato, habilitado, email="coci@ejemplo.com"):
        return self.enviar(plato.id, {"habilitado": habilitado}, email)

    def listar(self, consulta="", email="coci@ejemplo.com"):
        return self.client.get(f"/api/cocina/platos{consulta}", HTTP_AUTHORIZATION=f"Bearer {self.token(email)}")

    def habilitado(self, plato):
        return Plato.objects.get(pk=plato.pk).habilitado

    def pedir(self, plato):
        cuerpo = {"platos": [{"plato_id": plato.id, "cantidad": 1}], "modificaciones": "", "hora_recojo": "13:00"}
        return self.client.post("/api/pedidos", json.dumps(cuerpo), content_type="application/json",
                                HTTP_AUTHORIZATION=f"Bearer {self.token('ana@ejemplo.com')}")

    def test_rn_03_cocina_y_administrador_cambian_el_estado_de_un_plato(self):
        """RN-03: cocina y administrador (aunque no tenga el rol cocina), con el local abierto o cerrado."""
        r = self.cambiar(self.sopa, False)
        self.assertEqual((r.status_code, r.json()["habilitado"], self.habilitado(self.sopa)), (200, False, False))
        r = self.cambiar(self.sopa, True, email="admin@ejemplo.com")
        self.assertEqual((r.status_code, self.habilitado(self.sopa)), (200, True))
        Configuracion.objects.update(local_abierto=False)
        self.assertEqual(self.cambiar(self.pique, False).status_code, 200)
        self.assertFalse(self.habilitado(self.pique))

    def test_rn_03_otros_roles_reciben_403_y_sin_sesion_401(self):
        """RN-03: cliente y finanzas no pueden ver ni cambiar el estado de los platos."""
        self.crear("fin@ejemplo.com", ["finanzas"])
        for email in ("ana@ejemplo.com", "fin@ejemplo.com"):
            self.assertEqual(self.cambiar(self.sopa, False, email=email).status_code, 403, email)
            self.assertEqual(self.listar(email=email).status_code, 403, email)
        self.assertTrue(self.habilitado(self.sopa))
        self.assertEqual(self.client.get("/api/cocina/platos").status_code, 401)
        self.assertEqual(self.client.patch(f"/api/cocina/platos/{self.sopa.id}", "{}",
                                           content_type="application/json").status_code, 401)

    def test_lista_con_su_estado_filtra_y_pagina(self):
        datos = self.listar().json()
        self.assertEqual((datos["count"], [(p["nombre"], p["habilitado"]) for p in datos["results"]]),
                         (3, [("Jugo de Piña", False), ("Pique Macho", True), ("Sopa de Mani", True)]))
        self.assertEqual([p["nombre"] for p in self.listar("?habilitado=false").json()["results"]], ["Jugo de Piña"])
        self.assertEqual([p["nombre"] for p in self.listar("?nombre=sopa").json()["results"]], ["Sopa de Mani"])
        datos = self.listar("?page=2&page_size=2").json()
        self.assertEqual((datos["count"], [p["nombre"] for p in datos["results"]]), (3, ["Sopa de Mani"]))

    def test_parametros_o_cuerpo_invalidos_responden_400(self):
        for consulta in ("?page=0", "?page=x", "?page_size=500", "?habilitado=quizas", "?nombre=" + "x" * 81):
            self.assertEqual(self.listar(consulta).status_code, 400, consulta)
        for cuerpo in ({}, {"habilitado": "no"}, {"habilitado": 1}, {"habilitado": None}):
            r = self.enviar(self.sopa.id, cuerpo)
            self.assertEqual((r.status_code, r.json()["code"]), (400, "VAL-02"), cuerpo)
        self.assertTrue(self.habilitado(self.sopa))

    def test_un_plato_inexistente_responde_404(self):
        for plato_id in (999, 99999):
            r = self.enviar(plato_id, {"habilitado": False})
            self.assertEqual((r.status_code, r.json()["code"]), (404, "PLATO-01"), plato_id)

    def test_repetir_el_mismo_estado_no_es_un_error(self):
        self.assertEqual(self.cambiar(self.sopa, False).status_code, 200)
        self.assertEqual(self.cambiar(self.sopa, False).status_code, 200)
        self.assertFalse(self.habilitado(self.sopa))

    def test_rn_04_un_plato_deshabilitado_se_ve_en_el_menu_y_no_se_puede_pedir(self):
        """RN-04: el cambio se ve en el menu de los clientes y la compra lo rechaza; al habilitarlo vuelve a poderse."""
        self.cambiar(self.sopa, False)
        menu = self.client.get("/api/menu", HTTP_AUTHORIZATION=f"Bearer {self.token('ana@ejemplo.com')}").json()
        sopa = next(p for p in menu["results"] if p["nombre"] == "Sopa de Mani")
        self.assertEqual((sopa["habilitado"], sopa["se_puede_agregar"]), (False, False))
        r = self.pedir(self.sopa)
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-04"))
        self.assertEqual(Pedido.objects.count(), 0)
        self.cambiar(self.sopa, True)
        self.assertEqual(self.pedir(self.sopa).status_code, 201)

    def test_rn_04_los_pedidos_ya_confirmados_continuan(self):
        """RN-04: deshabilitar un plato no cambia los pedidos que ya lo incluyen."""
        momento = timezone.now()
        pedido = Pedido.objects.create(cliente=self.cliente, estado="pendiente", creado_en=momento,
                                       hora_recojo=momento + timedelta(minutes=45), pagado=True)
        DetallePedido.objects.create(pedido=pedido, plato=self.sopa, cantidad=2, precio_unitario=self.sopa.precio)
        self.cambiar(self.sopa, False)
        self.assertEqual(Pedido.objects.get(pk=pedido.pk).estado, "pendiente")
        self.assertEqual(DetallePedido.objects.filter(pedido=pedido).count(), 1)
        r = self.client.get(f"/api/cocina/pedidos/{pedido.id}",
                            HTTP_AUTHORIZATION=f"Bearer {self.token('coci@ejemplo.com')}")
        self.assertEqual((r.status_code, r.json()["estado"], len(r.json()["platos"])), (200, "pendiente", 1))
