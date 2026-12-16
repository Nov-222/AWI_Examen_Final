"""HU-04: ver el menu."""
from datetime import timedelta

from api.models import Configuracion, DisponibilidadDiaria, Plato
from api.servicios.menu_servicio import hoy

from .base import Base, CLAVE


class Menu(Base):
    def setUp(self):
        super().setUp()
        self.config = Configuracion.objects.create(id=1, local_abierto=True, max_platos_pedido=10)
        self.sopa = Plato.objects.create(nombre="Sopa de Mani", descripcion="Sopa", precio="30.00")
        self.pique = Plato.objects.create(nombre="Pique Macho", descripcion="Pique", precio="50.00")
        DisponibilidadDiaria.objects.create(plato=self.sopa, fecha=hoy(), porciones_totales=10, porciones_reservadas=3)
        DisponibilidadDiaria.objects.create(plato=self.pique, fecha=hoy() - timedelta(days=1), porciones_totales=9)

    def token(self, email="ana@ejemplo.com"):
        return self.post("/api/auth/login", {"email": email, "password": CLAVE}).json()["access_token"]

    def menu(self, consulta="", email="ana@ejemplo.com"):
        return self.client.get(f"/api/menu{consulta}", HTTP_AUTHORIZATION=f"Bearer {self.token(email)}")

    def plato(self, nombre):
        return next(p for p in self.menu().json()["results"] if p["nombre"] == nombre)

    def test_muestra_datos_y_porciones_de_hoy(self):
        sopa = self.plato("Sopa de Mani")
        self.assertEqual((sopa["precio"], sopa["porciones_disponibles"], sopa["se_puede_agregar"]), ("30.00", 7, True))

    def test_sin_porciones_hoy_no_se_puede_agregar(self):
        pique = self.plato("Pique Macho")
        self.assertEqual((pique["porciones_disponibles"], pique["se_puede_agregar"]), (0, False))

    def test_rn_04_un_plato_deshabilitado_no_se_puede_agregar(self):
        """RN-04: el plato deshabilitado se ve, pero no se puede agregar."""
        Plato.objects.filter(pk=self.sopa.pk).update(habilitado=False)
        sopa = self.plato("Sopa de Mani")
        self.assertEqual((sopa["habilitado"], sopa["se_puede_agregar"]), (False, False))

    def test_rn_13_con_el_local_cerrado_no_se_puede_agregar_nada(self):
        """RN-13: con el local cerrado solo se ven los platos."""
        Configuracion.objects.update(local_abierto=False)
        datos = self.menu().json()
        self.assertFalse(datos["local_abierto"])
        self.assertEqual(len(datos["results"]), 2)
        self.assertFalse(any(p["se_puede_agregar"] for p in datos["results"]))

    def test_filtra_ordena_y_pagina(self):
        self.assertEqual([p["nombre"] for p in self.menu("?nombre=sopa").json()["results"]], ["Sopa de Mani"])
        datos = self.menu("?ordering=-precio&page=2&page_size=1").json()
        self.assertEqual((datos["count"], [p["nombre"] for p in datos["results"]]), (2, ["Sopa de Mani"]))

    def test_parametros_invalidos_responden_400(self):
        for consulta in ("?page=0", "?page=x", "?page_size=500", "?ordering=password"):
            self.assertEqual(self.menu(consulta).status_code, 400, consulta)

    def test_sin_sesion_401_y_otro_rol_403(self):
        self.assertEqual(self.client.get("/api/menu").status_code, 401)
        self.crear("fin@ejemplo.com", ["finanzas"])
        self.assertEqual(self.menu(email="fin@ejemplo.com").status_code, 403)

    def test_cliente_sin_telefono_responde_403(self):
        self.crear("sin@ejemplo.com", ["cliente"], telefono="")
        r = self.menu(email="sin@ejemplo.com")
        self.assertEqual((r.status_code, r.json()["code"]), (403, "PERFIL-01"))
