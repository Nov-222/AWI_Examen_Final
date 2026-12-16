"""HU-01: renovacion del token con el token de refresco."""
from datetime import timedelta

from django.utils import timezone

from api.models import Rol, TokenRefresco, Usuario, UsuarioRol

from .base import Base, CLAVE, verificar_como_flask


class Refresco(Base):
    def sesion(self):
        return self.post("/api/auth/login", {"email": "ana@ejemplo.com", "password": CLAVE}).json()

    def test_refresco_entrega_nuevo_acceso_sin_pedir_la_clave(self):
        r = self.post("/api/auth/refresh", {"refresh_token": self.sesion()["refresh_token"]})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(verificar_como_flask(r.json()["access_token"])["sub"], str(self.cliente.id))

    def test_refresco_toma_los_roles_actuales(self):
        s = self.sesion()
        UsuarioRol.objects.create(usuario=self.cliente, rol=Rol.objects.get(nombre="cocina"))
        r = self.post("/api/auth/refresh", {"refresh_token": s["refresh_token"]})
        self.assertEqual(verificar_como_flask(r.json()["access_token"])["roles"], ["cliente", "cocina"])

    def test_refresco_revocado_vencido_o_de_usuario_inactivo_se_rechaza(self):
        s = self.sesion()
        TokenRefresco.objects.update(revocado=True)
        self.assertEqual(self.post("/api/auth/refresh", {"refresh_token": s["refresh_token"]}).status_code, 401)
        TokenRefresco.objects.update(revocado=False, expira_en=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.post("/api/auth/refresh", {"refresh_token": s["refresh_token"]}).status_code, 401)
        TokenRefresco.objects.update(expira_en=timezone.now() + timedelta(hours=1))
        Usuario.objects.update(activo=False)
        self.assertEqual(self.post("/api/auth/refresh", {"refresh_token": s["refresh_token"]}).status_code, 401)

    def test_un_token_de_acceso_no_sirve_como_refresco(self):
        r = self.post("/api/auth/refresh", {"refresh_token": self.sesion()["access_token"]})
        self.assertEqual((r.status_code, r.json()["code"]), (401, "AUTH-02"))
