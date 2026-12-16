"""HU-03: ver la cuenta propia y cerrar sesion."""
from api.models import TokenRefresco

from .base import Base, CLAVE


class CuentaYCierre(Base):
    def sesion(self, email="ana@ejemplo.com"):
        return self.post("/api/auth/login", {"email": email, "password": CLAVE}).json()

    def cuenta(self, token):
        return self.client.get("/api/cuenta", HTTP_AUTHORIZATION=f"Bearer {token}")

    def salir(self, refresco):
        return self.post("/api/auth/logout", {"refresh_token": refresco})

    def refrescar(self, refresco):
        return self.post("/api/auth/refresh", {"refresh_token": refresco})

    def test_ve_sus_datos_sin_la_clave(self):
        r = self.cuenta(self.sesion()["access_token"])
        self.assertEqual(r.status_code, 200)
        usuario = r.json()["usuario"]
        self.assertEqual((usuario["email"], usuario["telefono"], usuario["roles"]),
                         ("ana@ejemplo.com", "70000000", ["cliente"]))
        self.assertNotIn("password_hash", usuario)
        self.assertEqual(r["Cache-Control"], "no-store")

    def test_cada_quien_ve_solo_su_cuenta(self):
        self.crear("beto@ejemplo.com", ["cocina"])
        r = self.cuenta(self.sesion("beto@ejemplo.com")["access_token"])
        self.assertEqual((r.json()["usuario"]["email"], r.json()["usuario"]["roles"]),
                         ("beto@ejemplo.com", ["cocina"]))

    def test_sin_token_o_con_token_de_refresco_responde_401(self):
        self.assertEqual(self.client.get("/api/cuenta").status_code, 401)
        self.assertEqual(self.cuenta(self.sesion()["refresh_token"]).status_code, 401)

    def test_cerrar_sesion_invalida_el_refresco(self):
        refresco = self.sesion()["refresh_token"]
        self.assertEqual(self.salir(refresco).status_code, 200)
        self.assertEqual(self.refrescar(refresco).status_code, 401)

    def test_cerrar_sesion_no_cierra_las_otras(self):
        primera, segunda = self.sesion()["refresh_token"], self.sesion()["refresh_token"]
        self.salir(primera)
        self.assertEqual(self.refrescar(segunda).status_code, 200)

    def test_cerrar_dos_veces_no_es_error(self):
        refresco = self.sesion()["refresh_token"]
        self.salir(refresco)
        self.assertEqual(self.salir(refresco).status_code, 200)

    def test_token_invalido_no_revoca_nada(self):
        s = self.sesion()
        for token in ("basura", s["access_token"]):
            r = self.salir(token)
            self.assertEqual((r.status_code, r.json()["code"]), (401, "AUTH-02"))
        self.assertFalse(TokenRefresco.objects.filter(revocado=True).exists())
