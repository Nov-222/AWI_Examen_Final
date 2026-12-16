"""HU-07: ver mi historial de compras."""
from datetime import datetime, timedelta, timezone

from api.models import DetallePedido, Pedido, Plato

from .base import Base, CLAVE


class Historial(Base):
    def setUp(self):
        super().setUp()
        self.sopa = Plato.objects.create(nombre="Sopa de Mani", descripcion="Sopa", precio="30.00")
        self.pique = Plato.objects.create(nombre="Pique Macho", descripcion="Pique", precio="50.00")
        self.otro = self.crear("beto@ejemplo.com", ["cliente"])

    def pedir(self, ruta, email="ana@ejemplo.com"):
        token = self.post("/api/auth/login", {"email": email, "password": CLAVE}).json()["access_token"]
        return self.client.get(ruta, HTTP_AUTHORIZATION=f"Bearer {token}")

    def pedido(self, cliente=None, estado="pendiente", dia=16, modificaciones=None, lineas=None):
        """Crea un pedido hecho el `dia` de diciembre a las 12:00 de La Paz (16:00 UTC); recojo una hora despues."""
        creado = datetime(2026, 12, dia, 16, 0, tzinfo=timezone.utc)
        p = Pedido.objects.create(cliente=cliente or self.cliente, estado=estado, creado_en=creado,
                                  hora_recojo=creado + timedelta(hours=1), modificaciones=modificaciones,
                                  metodo_pago="qr", pagado=True)
        for plato, cantidad, precio in lineas or [(self.sopa, 2, "30.00")]:
            DetallePedido.objects.create(pedido=p, plato=plato, cantidad=cantidad, precio_unitario=precio)
        return p

    def test_lista_solo_los_pedidos_del_cliente_autenticado(self):
        propios = {self.pedido().id, self.pedido(dia=15).id}
        self.pedido(cliente=self.otro)
        datos = self.pedir("/api/mis-pedidos").json()
        self.assertEqual(datos["count"], 2)
        self.assertEqual({p["id"] for p in datos["results"]}, propios)

    def test_un_administrador_con_rol_cliente_solo_ve_los_suyos(self):
        admin = self.crear("admin@ejemplo.com", ["administrador", "cliente"])
        propio = self.pedido(cliente=admin)
        self.pedido()  # de Ana
        datos = self.pedir("/api/mis-pedidos", email="admin@ejemplo.com").json()
        self.assertEqual([p["id"] for p in datos["results"]], [propio.id])

    def test_sin_pedidos_devuelve_una_lista_vacia(self):
        datos = self.pedir("/api/mis-pedidos").json()
        self.assertEqual((datos["results"], datos["count"]), ([], 0))

    def test_los_mas_recientes_van_primero_y_se_pagina(self):
        viejo, medio, nuevo = self.pedido(dia=14), self.pedido(dia=15), self.pedido(dia=16)
        p1 = self.pedir("/api/mis-pedidos?page=1&page_size=2").json()
        self.assertEqual(([p["id"] for p in p1["results"]], p1["count"], p1["page"], p1["page_size"]),
                         ([nuevo.id, medio.id], 3, 1, 2))
        p2 = self.pedir("/api/mis-pedidos?page=2&page_size=2").json()
        self.assertEqual([p["id"] for p in p2["results"]], [viejo.id])
        antiguos = self.pedir("/api/mis-pedidos?ordering=creado_en").json()
        self.assertEqual([p["id"] for p in antiguos["results"]], [viejo.id, medio.id, nuevo.id])

    def test_cada_pedido_trae_platos_modificaciones_hora_de_recojo_y_total(self):
        self.pedido(modificaciones="Sin aji", lineas=[(self.sopa, 2, "30.00"), (self.pique, 1, "50.00")])
        p = self.pedir("/api/mis-pedidos").json()["results"][0]
        self.assertEqual((p["estado"], p["pagado"], p["modificaciones"], p["total"]),
                         ("pendiente", True, "Sin aji", "110.00"))
        # Se guarda en UTC y se muestra en La Paz (UTC-4)
        self.assertEqual((p["creado_en"], p["fecha_recojo"], p["hora_recojo"]),
                         ("2026-12-16T12:00:00-04:00", "2026-12-16", "13:00"))
        self.assertEqual([(l["nombre"], l["cantidad"], l["subtotal"]) for l in p["platos"]],
                         [("Sopa de Mani", 2, "60.00"), ("Pique Macho", 1, "50.00")])

    def test_sin_modificaciones_se_entrega_texto_vacio(self):
        self.pedido()
        self.assertEqual(self.pedir("/api/mis-pedidos").json()["results"][0]["modificaciones"], "")

    def test_el_total_usa_el_precio_de_la_compra_y_no_el_actual(self):
        self.pedido()
        Plato.objects.filter(pk=self.sopa.pk).update(precio="99.00")
        p = self.pedir("/api/mis-pedidos").json()["results"][0]
        self.assertEqual((p["total"], p["platos"][0]["precio_unitario"]), ("60.00", "30.00"))

    def test_el_estado_nuevo_se_ve_al_volver_a_pedir_la_lista(self):
        pedido = self.pedido()
        self.assertEqual(self.pedir("/api/mis-pedidos").json()["results"][0]["estado"], "pendiente")
        Pedido.objects.filter(pk=pedido.pk).update(estado="en_preparacion")
        self.assertEqual(self.pedir("/api/mis-pedidos").json()["results"][0]["estado"], "en_preparacion")

    def test_filtra_por_estado(self):
        self.pedido(estado="pendiente")
        listo = self.pedido(estado="preparado", dia=15)
        datos = self.pedir("/api/mis-pedidos?estado=preparado").json()
        self.assertEqual(([p["id"] for p in datos["results"]], datos["count"]), ([listo.id], 1))

    def test_formato_invalido_responde_400(self):
        for consulta in ("estado=cancelado", "ordering=precio", "page=0", "page_size=51", "page=abc"):
            r = self.pedir(f"/api/mis-pedidos?{consulta}")
            self.assertEqual((r.status_code, r.json()["code"]), (400, "VAL-02"), consulta)

    def test_un_pedido_propio_se_puede_consultar(self):
        pedido = self.pedido(modificaciones="Poco arroz")
        r = self.pedir(f"/api/mis-pedidos/{pedido.id}")
        self.assertEqual(r.status_code, 200)
        self.assertEqual((r.json()["id"], r.json()["total"], r.json()["modificaciones"]),
                         (pedido.id, "60.00", "Poco arroz"))

    def test_consultar_un_pedido_ajeno_responde_403(self):
        ajeno = self.pedido(cliente=self.otro, modificaciones="Dato privado")
        r = self.pedir(f"/api/mis-pedidos/{ajeno.id}")
        self.assertEqual((r.status_code, r.json()["code"]), (403, "PED-02"))
        self.assertNotIn("Dato privado", r.content.decode())

    def test_un_pedido_que_no_existe_responde_404(self):
        r = self.pedir("/api/mis-pedidos/99999")
        self.assertEqual((r.status_code, r.json()["code"]), (404, "PED-03"))

    def test_sin_sesion_401_otro_rol_403_y_sin_telefono_403(self):
        pedido = self.pedido()
        for ruta in ("/api/mis-pedidos", f"/api/mis-pedidos/{pedido.id}"):
            self.assertEqual(self.client.get(ruta).status_code, 401)
        self.crear("fin@ejemplo.com", ["finanzas"])
        r = self.pedir("/api/mis-pedidos", email="fin@ejemplo.com")
        self.assertEqual((r.status_code, r.json()["code"]), (403, "AUTH-06"))
        self.crear("sin@ejemplo.com", ["cliente"], telefono="")
        for ruta in ("/api/mis-pedidos", f"/api/mis-pedidos/{pedido.id}"):
            r = self.pedir(ruta, email="sin@ejemplo.com")
            self.assertEqual((r.status_code, r.json()["code"]), (403, "PERFIL-01"))

    def test_solo_acepta_get(self):
        r = self.post("/api/mis-pedidos", {})
        self.assertEqual(r.status_code, 405)
