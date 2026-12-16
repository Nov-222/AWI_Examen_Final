"""HU-08: ver los pedidos en cocina."""
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from api.models import Configuracion, DetallePedido, Pedido, Plato

from .base import Base, CLAVE


class Cocina(Base):
    def setUp(self):
        super().setUp()
        self.sopa = Plato.objects.create(nombre="Sopa de Mani", descripcion="Sopa", precio="30.00")
        self.pique = Plato.objects.create(nombre="Pique Macho", descripcion="Pique", precio="50.00")
        self.cocinero = self.crear("coci@ejemplo.com", ["cocina"])
        # Reloj fijo: 16/12/2026 a las 19:00 en La Paz (23:00 UTC). La jornada de hoy es ese dia en La Paz.
        reloj = datetime(2026, 12, 16, 23, 0, tzinfo=timezone.utc)
        parche = patch("api.servicios.cocina_servicio.ahora", return_value=reloj)
        parche.start()
        self.addCleanup(parche.stop)

    def pedir(self, ruta, email="coci@ejemplo.com"):
        token = self.post("/api/auth/login", {"email": email, "password": CLAVE}).json()["access_token"]
        return self.client.get(ruta, HTTP_AUTHORIZATION=f"Bearer {token}")

    def tablero(self, email="coci@ejemplo.com"):
        r = self.pedir("/api/cocina/pedidos", email)
        self.assertEqual(r.status_code, 200)
        return {c["id"]: c for c in r.json()["columnas"]}

    def pedido(self, estado="pendiente", hora=16, recojo_en=1, modificaciones=None, lineas=None, creado=None):
        """Pedido de Ana hecho hoy a las `hora` UTC (hora 16 = 12:00 en La Paz); recojo `recojo_en` horas despues.
        Con `creado` se fija otro momento exacto."""
        creado = creado or datetime(2026, 12, 16, hora, 0, tzinfo=timezone.utc)
        p = Pedido.objects.create(cliente=self.cliente, estado=estado, creado_en=creado,
                                  hora_recojo=creado + timedelta(hours=recojo_en), modificaciones=modificaciones,
                                  metodo_pago="qr", pagado=True)
        for plato, cantidad, precio in lineas or [(self.sopa, 2, "30.00")]:
            DetallePedido.objects.create(pedido=p, plato=plato, cantidad=cantidad, precio_unitario=precio)
        return p

    def test_hay_cuatro_columnas_en_orden(self):
        self.assertEqual(list(self.tablero()), ["pendiente", "en_preparacion", "preparado", "finalizados"])

    def test_cada_pedido_va_en_la_columna_de_su_estado(self):
        ids = {e: self.pedido(estado=e).id for e in ("pendiente", "en_preparacion", "preparado")}
        columnas = self.tablero()
        for estado, pedido_id in ids.items():
            self.assertEqual([p["id"] for p in columnas[estado]["results"]], [pedido_id])

    def test_finalizados_agrupa_recogido_y_no_recogido_y_deja_fuera_los_reembolsados(self):
        recogido = self.pedido(estado="recogido", hora=14)
        no_recogido = self.pedido(estado="no_recogido", hora=15)
        self.pedido(estado="reembolsado", hora=13)
        finalizados = self.tablero()["finalizados"]
        self.assertEqual(finalizados["count"], 2)
        self.assertEqual({p["id"] for p in finalizados["results"]}, {recogido.id, no_recogido.id})

    def test_solo_se_ven_los_pedidos_de_la_jornada_de_hoy_en_la_paz(self):
        """La jornada es el dia calendario en La Paz (UTC-4), no el dia UTC."""
        hoy = self.pedido()
        self.pedido(creado=datetime(2026, 12, 15, 16, 0, tzinfo=timezone.utc))                 # ayer
        self.pedido(estado="recogido", creado=datetime(2026, 12, 14, 16, 0, tzinfo=timezone.utc))  # hace dos dias
        self.pedido(creado=datetime(2026, 12, 16, 3, 59, tzinfo=timezone.utc))                 # 23:59 del 15 en La Paz
        tarde = self.pedido(creado=datetime(2026, 12, 17, 3, 59, tzinfo=timezone.utc))         # 23:59 del 16 en La Paz
        self.pedido(creado=datetime(2026, 12, 17, 4, 0, tzinfo=timezone.utc))                  # 00:00 del 17 en La Paz
        columnas = self.tablero()
        self.assertEqual(columnas["pendiente"]["count"], 2)
        self.assertEqual({p["id"] for p in columnas["pendiente"]["results"]}, {hoy.id, tarde.id})
        self.assertEqual(columnas["finalizados"]["count"], 0)

    def test_el_tablero_informa_la_fecha_y_si_el_local_esta_abierto(self):
        r = self.pedir("/api/cocina/pedidos").json()
        self.assertEqual((r["fecha"], r["local_abierto"]), ("2026-12-16", False))  # sin configuracion: cerrado
        Configuracion.objects.create(id=1, local_abierto=True, max_platos_pedido=5)
        self.assertTrue(self.pedir("/api/cocina/pedidos").json()["local_abierto"])

    def test_los_pedidos_con_modificaciones_se_distinguen(self):
        con = self.pedido(modificaciones="Sin aji")
        sin = self.pedido(modificaciones="   ")
        tarjetas = {p["id"]: p for p in self.tablero()["pendiente"]["results"]}
        self.assertEqual((tarjetas[con.id]["con_modificaciones"], tarjetas[sin.id]["con_modificaciones"]), (True, False))

    def test_la_tarjeta_trae_cliente_recojo_unidades_y_total(self):
        self.pedido(recojo_en=1, lineas=[(self.sopa, 2, "30.00"), (self.pique, 1, "50.00")])
        tarjeta = self.tablero()["pendiente"]["results"][0]
        self.assertEqual((tarjeta["cliente"], tarjeta["hora_recojo"], tarjeta["unidades"], tarjeta["total"]),
                         ("Ana Perez", "13:00", 3, "110.00"))  # 17:00 UTC = 13:00 en La Paz

    def test_los_activos_salen_por_hora_de_recojo(self):
        tarde, pronto, medio = self.pedido(recojo_en=3), self.pedido(recojo_en=1), self.pedido(recojo_en=2)
        ids = [p["id"] for p in self.tablero()["pendiente"]["results"]]
        self.assertEqual(ids, [pronto.id, medio.id, tarde.id])

    def test_cada_columna_muestra_un_maximo_y_entrega_el_total_real(self):
        viejo, medio, nuevo = (self.pedido(estado="recogido", hora=h) for h in (13, 14, 15))
        with patch("api.servicios.cocina_servicio.LIMITE_FINALIZADOS", 2):
            finalizados = self.tablero()["finalizados"]
        self.assertEqual(finalizados["count"], 3)
        self.assertEqual([p["id"] for p in finalizados["results"]], [nuevo.id, medio.id])  # los mas recientes

    def test_un_pedido_nuevo_aparece_al_volver_a_pedir_el_tablero(self):
        self.assertEqual(self.tablero()["pendiente"]["count"], 0)
        nuevo = self.pedido()
        pendientes = self.tablero()["pendiente"]
        self.assertEqual((pendientes["count"], [p["id"] for p in pendientes["results"]]), (1, [nuevo.id]))

    def test_el_detalle_trae_cliente_telefono_platos_modificaciones_total_y_estado(self):
        pedido = self.pedido(estado="en_preparacion", modificaciones="Poco arroz",
                             lineas=[(self.sopa, 2, "30.00"), (self.pique, 1, "50.00")])
        d = self.pedir(f"/api/cocina/pedidos/{pedido.id}").json()
        self.assertEqual((d["estado"], d["modificaciones"], d["total"], d["hora_recojo"]),
                         ("en_preparacion", "Poco arroz", "110.00", "13:00"))
        self.assertEqual(d["cliente"], {"nombre": "Ana Perez", "telefono": "70000000"})
        self.assertEqual([(l["nombre"], l["cantidad"], l["subtotal"]) for l in d["platos"]],
                         [("Sopa de Mani", 2, "60.00"), ("Pique Macho", 1, "50.00")])

    def test_el_total_usa_el_precio_de_la_compra(self):
        pedido = self.pedido()
        Plato.objects.filter(pk=self.sopa.pk).update(precio="99.00")
        self.assertEqual(self.pedir(f"/api/cocina/pedidos/{pedido.id}").json()["total"], "60.00")

    def test_un_pedido_que_no_existe_responde_404(self):
        r = self.pedir("/api/cocina/pedidos/99999")
        self.assertEqual((r.status_code, r.json()["code"]), (404, "PED-03"))

    def test_sin_sesion_401_y_solo_cocina_o_administrador_entran(self):
        pedido = self.pedido()
        self.crear("fin@ejemplo.com", ["finanzas"])
        self.crear("admin@ejemplo.com", ["administrador", "cocina"])
        for ruta in ("/api/cocina/pedidos", f"/api/cocina/pedidos/{pedido.id}"):
            self.assertEqual(self.client.get(ruta).status_code, 401)
            for email in ("ana@ejemplo.com", "fin@ejemplo.com"):  # un cliente y finanzas
                r = self.pedir(ruta, email)
                self.assertEqual((r.status_code, r.json()["code"]), (403, "AUTH-06"), (ruta, email))
            self.assertEqual(self.pedir(ruta, "admin@ejemplo.com").status_code, 200, ruta)

    def test_solo_acepta_get(self):
        self.assertEqual(self.post("/api/cocina/pedidos", {}).status_code, 405)
