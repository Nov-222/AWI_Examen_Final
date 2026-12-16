"""Base de las pruebas de Flask. Corren contra el PostgreSQL de Docker (con el seed cargado), no contra SQLite:
la zona horaria y las sumas deben comportarse como en produccion. Flask solo lee, asi que las pruebas
tambien leen: no insertan nada y comparan la API con consultas SQL independientes."""
import time
import unittest

import jwt

from api import config, crear_app
from api.comun import base_datos


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = crear_app()
        cls.cliente = cls.app.test_client()

    def token(self, roles=("finanzas",), **cambios):
        ahora = int(time.time())
        datos = {"sub": "7", "username": "prueba@ejemplo.com", "roles": list(roles),
                 "iat": ahora, "exp": ahora + 300, "iss": config.JWT_ISSUER, **cambios}
        return jwt.encode(datos, config.JWT_SECRET_KEY, algorithm="HS256")

    def get(self, ruta, roles=("finanzas",), token=None):
        return self.cliente.get(ruta, headers={"Authorization": f"Bearer {token or self.token(roles)}"})

    def consulta(self, sql, parametros=()):
        """Consulta directa a la base, para comparar con lo que responde la API."""
        with base_datos.conexion() as con:
            return con.execute(sql, parametros).fetchall()

    def dia_con_pedidos(self):
        """El dia (en La Paz) mas reciente con pedidos y cuantos tiene."""
        filas = self.consulta("""SELECT (creado_en AT TIME ZONE 'America/La_Paz')::date AS dia, count(*) AS n
                                 FROM pedido GROUP BY 1 ORDER BY 1 DESC LIMIT 1""")
        if not filas:
            self.skipTest("La base no tiene pedidos: espera a que termine el seed.")
        return filas[0]["dia"], filas[0]["n"]
