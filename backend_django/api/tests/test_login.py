"""HU-01: ingreso con correo y contrasena."""
from django.conf import settings

from .base import Base, CLAVE, verificar_como_flask


class LoginConClave(Base):
    def test_ingreso_correcto_entrega_token_con_los_campos_del_artefacto(self):
        r = self.post("/api/auth/login", {"email": "ana@ejemplo.com", "password": CLAVE})
        self.assertEqual(r.status_code, 200)
        cuerpo = r.json()
        datos = verificar_como_flask(cuerpo["access_token"])
        self.assertEqual(datos["sub"], str(self.cliente.id))
        self.assertEqual(datos["username"], "ana@ejemplo.com")
        self.assertEqual(datos["roles"], ["cliente"])
        self.assertEqual(datos["iss"], settings.JWT_ISSUER)
        self.assertTrue(cuerpo["refresh_token"])
        self.assertTrue(cuerpo["usuario"]["perfil_completo"])

    def test_administrador_trae_todos_sus_roles_en_el_token(self):
        self.crear("admin@ejemplo.com", ["administrador", "cocina", "finanzas", "cliente"])
        r = self.post("/api/auth/login", {"email": "admin@ejemplo.com", "password": CLAVE})
        self.assertEqual(sorted(verificar_como_flask(r.json()["access_token"])["roles"]),
                         ["administrador", "cliente", "cocina", "finanzas"])

    def test_el_correo_no_distingue_mayusculas(self):
        r = self.post("/api/auth/login", {"email": "ANA@Ejemplo.com", "password": CLAVE})
        self.assertEqual(r.status_code, 200)

    def test_clave_incorrecta_responde_401_con_mensaje(self):
        r = self.post("/api/auth/login", {"email": "ana@ejemplo.com", "password": "mala"})
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["code"], "AUTH-01")
        self.assertIn("incorrectas", r.json()["description"])

    def test_usuario_inexistente_responde_401(self):
        r = self.post("/api/auth/login", {"email": "nadie@ejemplo.com", "password": CLAVE})
        self.assertEqual(r.status_code, 401)

    def test_usuario_inactivo_responde_401_aunque_la_clave_sea_correcta(self):
        self.crear("baja@ejemplo.com", ["cliente"], activo=False)
        r = self.post("/api/auth/login", {"email": "baja@ejemplo.com", "password": CLAVE})
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["code"], "AUTH-01")

    def test_usuario_sin_clave_solo_google_o_github_no_entra_por_clave(self):
        self.crear("social@ejemplo.com", ["cliente"], clave=None)
        r = self.post("/api/auth/login", {"email": "social@ejemplo.com", "password": CLAVE})
        self.assertEqual(r.status_code, 401)

    def test_formato_invalido_responde_400(self):
        self.assertEqual(self.post("/api/auth/login", {"email": "ana@ejemplo.com"}).status_code, 400)
        r = self.client.post("/api/auth/login", "no es json", content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_solo_acepta_post(self):
        self.assertEqual(self.client.get("/api/auth/login").status_code, 405)
