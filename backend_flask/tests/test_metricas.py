"""HU-18: ver las metricas (Flask, solo lectura). Se comparan con consultas SQL escritas aparte."""
import unittest
from datetime import timedelta
from decimal import Decimal

from api.servicios.metricas_servicio import elegir_extremos

from .base import Base

RUTA = "/api/finanzas/metricas"
_DIA = "(p.creado_en AT TIME ZONE 'America/La_Paz')::date"


class Acceso(Base):
    def test_sin_token_responde_401(self):
        r = self.cliente.get(RUTA)
        self.assertEqual((r.status_code, r.get_json()["code"]), (401, "AUTH-05"))

    def test_solo_el_administrador_entra_otros_roles_reciben_403(self):
        for roles in (("finanzas",), ("cliente",), ("cocina",), ("finanzas", "cocina", "cliente")):
            r = self.get(RUTA, roles=roles)
            self.assertEqual((r.status_code, r.get_json()["code"]), (403, "AUTH-06"), roles)
        for roles in (("administrador",), ("administrador", "cocina", "finanzas", "cliente")):
            self.assertEqual(self.get(RUTA, roles=roles).status_code, 200, roles)

    def test_solo_lee_cualquier_otro_metodo_responde_405(self):
        cabecera = {"Authorization": f"Bearer {self.token(('administrador',))}"}
        for metodo in ("post", "put", "patch", "delete"):
            r = getattr(self.cliente, metodo)(RUTA, json={}, headers=cabecera)
            self.assertEqual((r.status_code, r.get_json()["code"]), (405, "HTTP-405"), metodo)


class Formato(Base):
    def test_fechas_invalidas_responden_400(self):
        for consulta in ("fecha=2026-13-01", "desde=hoy", "hasta=2026-02-30", "fecha=26-1-1"):
            r = self.get(f"{RUTA}?{consulta}", roles=("administrador",))
            self.assertEqual((r.status_code, r.get_json()["code"]), (400, "VAL-02"), consulta)

    def test_fecha_junto_con_rango_responde_400(self):
        r = self.get(f"{RUTA}?fecha=2026-01-01&desde=2026-01-01", roles=("administrador",))
        self.assertEqual((r.status_code, r.get_json()["code"]), (400, "VAL-02"))

    def test_desde_posterior_a_hasta_responde_400(self):
        r = self.get(f"{RUTA}?desde=2026-02-01&hasta=2026-01-01", roles=("administrador",))
        self.assertEqual((r.status_code, r.get_json()["code"]), (400, "VAL-02"))


class Calculos(Base):
    def api(self, consulta=""):
        r = self.get(f"{RUTA}?{consulta}", roles=("administrador",))
        self.assertEqual(r.status_code, 200)
        return r.get_json()

    def esperado(self, desde=None, hasta=None):
        """(ingresos, {plato: cantidad}) calculados con SQL propio; los dias se cuentan en La Paz."""
        condicion, parametros = "TRUE", ()
        if desde is not None:
            condicion, parametros = f"{_DIA} BETWEEN %s AND %s", (desde, hasta)
        ingresos = self.consulta(f"""
            SELECT (SELECT COALESCE(SUM(d.cantidad * d.precio_unitario), 0) FROM detalle_pedido d
                    WHERE d.pedido_id IN (SELECT p.id FROM pedido p WHERE p.estado <> 'reembolsado' AND {condicion}))
                 - (SELECT COALESCE(SUM(a.monto), 0) FROM auditoria a
                    WHERE a.accion = 'reembolso_parcial'
                      AND a.pedido_id IN (SELECT p.id FROM pedido p WHERE p.estado <> 'reembolsado' AND {condicion}))
                   AS v""", parametros * 2)[0]["v"]
        platos = self.consulta(f"""
            SELECT pl.nombre, COALESCE((SELECT SUM(d.cantidad) FROM detalle_pedido d JOIN pedido p ON p.id = d.pedido_id
                                        WHERE d.plato_id = pl.id AND p.estado <> 'reembolsado' AND {condicion}), 0) AS n
            FROM plato pl""", parametros)
        return ingresos, {f["nombre"]: int(f["n"]) for f in platos}

    def comparar(self, respuesta, desde=None, hasta=None):
        ingresos, platos = self.esperado(desde, hasta)
        self.assertEqual(Decimal(respuesta["ingresos"]), ingresos)
        self.assertEqual({p["nombre"]: p["cantidad"] for p in respuesta["platos"]}, platos)
        self.assertEqual(respuesta["total_platos_vendidos"], sum(platos.values()))

    def test_sin_filtro_coincide_con_sql(self):
        self.dia_con_pedidos()
        self.comparar(self.api())

    def test_un_dia_coincide_con_sql_en_hora_de_la_paz(self):
        dia, _ = self.dia_con_pedidos()
        self.comparar(self.api(f"fecha={dia}"), dia, dia)

    def test_un_rango_incluye_ambos_extremos(self):
        dia, _ = self.dia_con_pedidos()
        desde = dia - timedelta(days=3)
        self.comparar(self.api(f"desde={desde}&hasta={dia}"), desde, dia)

    def test_mas_y_menos_vendido_salen_de_la_lista_de_platos(self):
        self.dia_con_pedidos()
        r = self.api()
        cantidades = [p["cantidad"] for p in r["platos"]]
        self.assertEqual(r["plato_mas_vendido"]["cantidad"], max(cantidades))
        self.assertEqual(r["plato_menos_vendido"]["cantidad"], min(cantidades))
        self.assertEqual(cantidades, sorted(cantidades, reverse=True))

    def test_los_reembolsados_no_cuentan_como_vendidos(self):
        self.dia_con_pedidos()
        todos = self.consulta("SELECT COALESCE(SUM(cantidad), 0) AS n FROM detalle_pedido")[0]["n"]
        if self.consulta("SELECT 1 FROM pedido WHERE estado = 'reembolsado' LIMIT 1") == []:
            self.skipTest("El seed no tiene pedidos reembolsados.")
        self.assertLess(self.api()["total_platos_vendidos"], todos)

    def test_un_periodo_sin_ventas_da_cero_y_ningun_plato_destacado(self):
        r = self.api("fecha=1900-01-01")
        self.assertEqual(r["ingresos"], "0.00")
        self.assertEqual(r["total_platos_vendidos"], 0)
        self.assertIsNone(r["plato_mas_vendido"])
        self.assertIsNone(r["plato_menos_vendido"])
        self.assertTrue(all(p["cantidad"] == 0 for p in r["platos"]))


class Extremos(unittest.TestCase):
    def test_en_un_empate_gana_el_nombre_que_va_primero(self):
        platos = [{"id": 1, "nombre": "B", "cantidad": 5}, {"id": 2, "nombre": "A", "cantidad": 5},
                  {"id": 3, "nombre": "D", "cantidad": 1}, {"id": 4, "nombre": "C", "cantidad": 1}]
        mas, menos = elegir_extremos(platos)
        self.assertEqual((mas["nombre"], menos["nombre"]), ("A", "C"))

    def test_sin_ventas_no_hay_extremos(self):
        self.assertEqual(elegir_extremos([{"id": 1, "nombre": "A", "cantidad": 0}]), (None, None))
        self.assertEqual(elegir_extremos([]), (None, None))
