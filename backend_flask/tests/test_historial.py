"""HU-13: ver el historial general (Flask, solo lectura)."""
import time
from datetime import timedelta
from decimal import Decimal

import jwt
import psycopg

from api import config
from api.comun import base_datos

from .base import Base

RUTA = "/api/finanzas/pedidos"


class Acceso(Base):
    def test_sin_token_responde_401(self):
        r = self.cliente.get(RUTA)
        self.assertEqual((r.status_code, r.get_json()["code"]), (401, "AUTH-05"))

    def test_token_invalido_o_ajeno_responde_401(self):
        ahora = int(time.time())
        base = {"sub": "7", "roles": ["finanzas"], "iat": ahora, "exp": ahora + 300, "iss": config.JWT_ISSUER}
        casos = {
            "firmado con otra clave": jwt.encode(base, "otra-clave-distinta-de-64-caracteres-o-mas-" * 2, algorithm="HS256"),
            "vencido": self.token(exp=ahora - 10),
            "emisor distinto": self.token(iss="otro"),
            "sin exp": jwt.encode({k: v for k, v in base.items() if k != "exp"}, config.JWT_SECRET_KEY, algorithm="HS256"),
            "de refresco": self.token(typ="refresh"),
            "sub no numerico": self.token(sub="abc"),
        }
        for nombre, token in casos.items():
            r = self.get(RUTA, token=token)
            self.assertEqual((r.status_code, r.get_json()["code"]), (401, "AUTH-05"), nombre)

    def test_solo_finanzas_y_administrador_entran_otros_roles_reciben_403(self):
        for roles in (("cliente",), ("cocina",), ("cliente", "cocina")):
            r = self.get(RUTA, roles=roles)
            self.assertEqual((r.status_code, r.get_json()["code"]), (403, "AUTH-06"), roles)
        for roles in (("finanzas",), ("administrador",), ("administrador", "cocina", "finanzas", "cliente")):
            self.assertEqual(self.get(RUTA, roles=roles).status_code, 200, roles)

    def test_solo_lee_cualquier_otro_metodo_responde_405(self):
        cabecera = {"Authorization": f"Bearer {self.token()}"}
        for metodo in ("post", "put", "patch", "delete"):
            r = getattr(self.cliente, metodo)(RUTA, json={"estado": "recogido"}, headers=cabecera)
            self.assertEqual((r.status_code, r.get_json()["code"]), (405, "HTTP-405"), metodo)

    def test_el_usuario_de_la_base_no_puede_escribir(self):
        with self.assertRaises(psycopg.Error):
            with base_datos.conexion() as con:
                con.execute("UPDATE pedido SET estado = 'recogido' WHERE id = -1")
        with self.assertRaises(psycopg.Error):  # y tampoco puede leer las sesiones
            with base_datos.conexion() as con:
                con.execute("SELECT 1 FROM token_refresco")

    def test_una_ruta_que_no_existe_responde_404_en_json(self):
        r = self.get("/api/finanzas/otra-cosa")
        self.assertEqual((r.status_code, r.get_json()["code"]), (404, "HTTP-404"))


class Formato(Base):
    def test_parametros_invalidos_responden_400(self):
        casos = ["fecha=16-12-2026", "fecha=2026-13-45", "fecha=20261216", "fecha=abc", "desde=2026-1-1",
                 "fecha=2026-12-16&desde=2026-12-01", "fecha=2026-12-16&hasta=2026-12-20",
                 "desde=2026-12-20&hasta=2026-12-01", "ordering=precio", "ordering=--total", "estado=cancelado",
                 "page=0", "page=abc", "page=-1", "page_size=0", "page_size=101", "page_size=1000000"]
        for consulta in casos:
            r = self.get(f"{RUTA}?{consulta}")
            self.assertEqual((r.status_code, r.get_json()["code"]), (400, "VAL-02"), consulta)

    def test_un_filtro_vacio_se_ignora(self):
        self.assertEqual(self.get(f"{RUTA}?fecha=&desde=&hasta=&estado=").status_code, 200)


class Historial(Base):
    def test_lista_pedidos_con_fecha_cliente_total_y_estado(self):
        self.dia_con_pedidos()
        datos = self.get(f"{RUTA}?page_size=5").get_json()
        self.assertEqual(set(datos), {"results", "count", "page", "page_size"})
        self.assertEqual((datos["page"], datos["page_size"], len(datos["results"])), (1, 5, 5))
        for p in datos["results"]:
            self.assertEqual(set(p), {"id", "creado_en", "cliente", "estado", "total"})
            self.assertRegex(p["creado_en"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}-04:00$")  # hora de La Paz
            self.assertRegex(p["total"], r"^\d+\.\d{2}$")
            self.assertTrue(p["cliente"])

    def test_el_total_es_la_suma_de_las_lineas_del_pedido(self):
        self.dia_con_pedidos()
        for p in self.get(f"{RUTA}?page_size=10").get_json()["results"]:
            esperado = self.consulta("SELECT COALESCE(SUM(cantidad * precio_unitario), 0) AS t FROM detalle_pedido "
                                     "WHERE pedido_id = %s", [p["id"]])[0]["t"]
            self.assertEqual(Decimal(p["total"]), esperado, p["id"])

    def test_el_cliente_es_el_del_pedido(self):
        self.dia_con_pedidos()
        p = self.get(f"{RUTA}?page_size=1").get_json()["results"][0]
        u = self.consulta("SELECT u.nombre, u.apellido_paterno, u.apellido_materno FROM pedido p "
                          "JOIN usuario u ON u.id = p.cliente_id WHERE p.id = %s", [p["id"]])[0]
        self.assertEqual(p["cliente"], " ".join(x for x in (u["nombre"], u["apellido_paterno"], u["apellido_materno"]) if x))

    def test_ve_los_pedidos_de_todos_los_clientes_y_el_total_coincide_con_la_base(self):
        esperado = self.consulta("SELECT count(*) AS n FROM pedido")[0]["n"]
        self.assertEqual(self.get(f"{RUTA}?page_size=1").get_json()["count"], esperado)

    def test_pagina_sin_repetir_ni_saltarse_pedidos(self):
        self.dia_con_pedidos()
        p1 = self.get(f"{RUTA}?page=1&page_size=7").get_json()
        p2 = self.get(f"{RUTA}?page=2&page_size=7").get_json()
        ids1, ids2 = [p["id"] for p in p1["results"]], [p["id"] for p in p2["results"]]
        self.assertEqual((len(ids1), len(ids2), p2["page"]), (7, 7, 2))
        self.assertFalse(set(ids1) & set(ids2))
        junto = [p["id"] for p in self.get(f"{RUTA}?page=1&page_size=14").get_json()["results"]]
        self.assertEqual(ids1 + ids2, junto)

    def test_una_pagina_mas_alla_del_final_viene_vacia(self):
        datos = self.get(f"{RUTA}?page=100000&page_size=100").get_json()
        self.assertEqual(datos["results"], [])

    def test_ordena_por_fecha_en_el_servidor(self):
        self.dia_con_pedidos()
        recientes = [p["creado_en"] for p in self.get(f"{RUTA}?ordering=-creado_en&page_size=20").get_json()["results"]]
        antiguos = [p["creado_en"] for p in self.get(f"{RUTA}?ordering=creado_en&page_size=20").get_json()["results"]]
        self.assertEqual(recientes, sorted(recientes, reverse=True))
        self.assertEqual(antiguos, sorted(antiguos))
        esperado = self.consulta("SELECT max(creado_en) AS m FROM pedido")[0]["m"]
        self.assertEqual(recientes[0][:16], esperado.astimezone(self._zona()).isoformat()[:16])

    def test_ordena_por_total(self):
        self.dia_con_pedidos()
        mayor = [Decimal(p["total"]) for p in self.get(f"{RUTA}?ordering=-total&page_size=20").get_json()["results"]]
        menor = [Decimal(p["total"]) for p in self.get(f"{RUTA}?ordering=total&page_size=20").get_json()["results"]]
        self.assertEqual(mayor, sorted(mayor, reverse=True))
        self.assertEqual(menor, sorted(menor))
        maximo = self.consulta("SELECT max(t) AS m FROM (SELECT sum(cantidad * precio_unitario) AS t "
                               "FROM detalle_pedido GROUP BY pedido_id) x")[0]["m"]
        self.assertEqual(mayor[0], maximo)

    def test_ordena_por_cliente_y_por_estado(self):
        self.dia_con_pedidos()
        clientes = [p["cliente"] for p in self.get(f"{RUTA}?ordering=cliente&page_size=30").get_json()["results"]]
        self.assertEqual(len(clientes), 30)
        estados = [p["estado"] for p in self.get(f"{RUTA}?ordering=estado&page_size=30").get_json()["results"]]
        self.assertEqual(estados, sorted(estados))
        estados = [p["estado"] for p in self.get(f"{RUTA}?ordering=-estado&page_size=30").get_json()["results"]]
        self.assertEqual(estados, sorted(estados, reverse=True))

    def test_filtra_por_estado(self):
        self.dia_con_pedidos()
        esperado = self.consulta("SELECT count(*) AS n FROM pedido WHERE estado = 'recogido'")[0]["n"]
        datos = self.get(f"{RUTA}?estado=recogido&page_size=50").get_json()
        self.assertEqual(datos["count"], esperado)
        self.assertTrue(all(p["estado"] == "recogido" for p in datos["results"]))

    def test_filtra_por_una_fecha(self):
        dia, cuantos = self.dia_con_pedidos()
        datos = self.get(f"{RUTA}?fecha={dia}&page_size=100").get_json()
        self.assertEqual(datos["count"], cuantos)
        self.assertTrue(all(p["creado_en"].startswith(str(dia)) for p in datos["results"]))

    def test_filtra_por_un_rango_de_fechas_con_ambos_extremos_incluidos(self):
        dia, _ = self.dia_con_pedidos()
        desde = dia - timedelta(days=3)
        esperado = self.consulta("SELECT count(*) AS n FROM pedido WHERE (creado_en AT TIME ZONE 'America/La_Paz')::date "
                                 "BETWEEN %s AND %s", [desde, dia])[0]["n"]
        datos = self.get(f"{RUTA}?desde={desde}&hasta={dia}&page_size=100").get_json()
        self.assertEqual(datos["count"], esperado)
        fechas = [p["creado_en"][:10] for p in datos["results"]]
        self.assertTrue(all(str(desde) <= f <= str(dia) for f in fechas))

    def test_un_rango_con_un_solo_extremo_funciona(self):
        dia, _ = self.dia_con_pedidos()
        hasta = self.consulta("SELECT count(*) AS n FROM pedido WHERE (creado_en AT TIME ZONE 'America/La_Paz')::date <= %s", [dia])[0]["n"]
        self.assertEqual(self.get(f"{RUTA}?hasta={dia}&page_size=1").get_json()["count"], hasta)
        desde = self.consulta("SELECT count(*) AS n FROM pedido WHERE (creado_en AT TIME ZONE 'America/La_Paz')::date >= %s", [dia])[0]["n"]
        self.assertEqual(self.get(f"{RUTA}?desde={dia}&page_size=1").get_json()["count"], desde)

    def test_el_dia_se_cuenta_en_hora_de_la_paz_y_no_en_utc(self):
        """Los pedidos de la noche en La Paz (UTC-4) ya son del dia siguiente en UTC: el filtro no debe perderlos."""
        filas = self.consulta("""SELECT (creado_en AT TIME ZONE 'America/La_Paz')::date AS dia, count(*) AS n
                                 FROM pedido WHERE (creado_en AT TIME ZONE 'America/La_Paz')::date
                                   <> (creado_en AT TIME ZONE 'UTC')::date
                                 GROUP BY 1 ORDER BY 2 DESC LIMIT 1""")
        if not filas:
            self.skipTest("No hay pedidos que cambien de dia entre La Paz y UTC.")
        dia = filas[0]["dia"]
        esperado = self.consulta("SELECT count(*) AS n FROM pedido WHERE (creado_en AT TIME ZONE 'America/La_Paz')::date = %s", [dia])[0]["n"]
        self.assertEqual(self.get(f"{RUTA}?fecha={dia}&page_size=1").get_json()["count"], esperado)

    def test_combina_fecha_estado_y_orden(self):
        dia, _ = self.dia_con_pedidos()
        desde = dia - timedelta(days=30)
        esperado = self.consulta("SELECT count(*) AS n FROM pedido WHERE estado = 'recogido' AND "
                                 "(creado_en AT TIME ZONE 'America/La_Paz')::date BETWEEN %s AND %s", [desde, dia])[0]["n"]
        datos = self.get(f"{RUTA}?desde={desde}&hasta={dia}&estado=recogido&ordering=-total&page_size=50").get_json()
        self.assertEqual(datos["count"], esperado)
        totales = [Decimal(p["total"]) for p in datos["results"]]
        self.assertEqual(totales, sorted(totales, reverse=True))

    @staticmethod
    def _zona():
        from api.servicios.historial_servicio import ZONA
        return ZONA
