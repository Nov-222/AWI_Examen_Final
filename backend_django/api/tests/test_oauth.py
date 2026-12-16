"""HU-01: ingreso con Google y GitHub."""
from datetime import timedelta
from unittest import mock

from django.core import signing
from django.utils import timezone

from api.integraciones import oauth_cliente
from api.models import CodigoOAuth, Identidad, Usuario
from api.repositorios import usuario_repositorio as usuario_repo

from .base import Base, CLAVE, verificar_como_flask


class Oauth(Base):
    def perfil(self, **kw):
        base = dict(id_proveedor="g-1", email="nuevo@ejemplo.com", email_verificado=True, nombre="Nora", apellido="Rios")
        base.update(kw)
        return oauth_cliente.PerfilExterno(**base)

    def state(self, proveedor="google"):
        return signing.dumps({"p": proveedor, "n": "x"}, salt="oauth-state")

    def callback(self, perfil, proveedor="google", state=None):
        with mock.patch("api.integraciones.oauth_cliente.obtener_perfil", return_value=perfil):
            return self.client.get(f"/api/auth/oauth/{proveedor}/callback",
                                   {"code": "c", "state": state or self.state(proveedor)})

    def codigo_de(self, respuesta):
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn("/auth/callback?codigo=", respuesta["Location"])
        self.assertNotIn("access_token", respuesta["Location"])  # el token nunca va en la direccion
        return respuesta["Location"].split("codigo=")[1]

    def test_inicio_redirige_al_proveedor_con_state_firmado(self):
        for p, host in (("google", "accounts.google.com"), ("github", "github.com")):
            r = self.client.get(f"/api/auth/oauth/{p}/login")
            self.assertEqual(r.status_code, 302)
            self.assertIn(host, r["Location"])
            self.assertIn("state=", r["Location"])

    def test_proveedor_desconocido_responde_404(self):
        self.assertEqual(self.client.get("/api/auth/oauth/facebook/login").status_code, 404)

    def test_correo_existente_se_vincula_sin_crear_otro_usuario(self):
        antes = Usuario.objects.count()
        self.codigo_de(self.callback(self.perfil(email="ANA@ejemplo.com")))
        self.assertEqual(Usuario.objects.count(), antes)
        self.assertEqual(Identidad.objects.get().usuario_id, self.cliente.id)

    def test_correo_nuevo_crea_cliente_con_perfil_incompleto(self):
        codigo = self.codigo_de(self.callback(self.perfil()))
        nuevo = Usuario.objects.get(email="nuevo@ejemplo.com")
        self.assertEqual(usuario_repo.roles_de(nuevo.id), ["cliente"])
        self.assertEqual(nuevo.telefono, "")
        r = self.post("/api/auth/canjear-codigo", {"codigo": codigo})
        self.assertFalse(r.json()["usuario"]["perfil_completo"])

    def test_segundo_ingreso_usa_la_identidad_y_no_duplica(self):
        self.codigo_de(self.callback(self.perfil()))
        self.codigo_de(self.callback(self.perfil(email="otro@ejemplo.com")))  # mismo id_proveedor
        self.assertEqual(Identidad.objects.count(), 1)
        self.assertEqual(Usuario.objects.filter(email="otro@ejemplo.com").count(), 0)

    def test_correo_no_verificado_se_rechaza_y_no_se_crea_nada(self):
        antes = Usuario.objects.count()
        r = self.callback(self.perfil(email_verificado=False))
        self.assertIn("error=AUTH-04", r["Location"])
        self.assertEqual(Usuario.objects.count(), antes)
        self.assertEqual(Identidad.objects.count(), 0)

    def test_state_alterado_o_de_otro_proveedor_se_rechaza(self):
        self.assertIn("error=AUTH-04", self.callback(self.perfil(), state="falso")["Location"])
        self.assertIn("error=AUTH-04", self.callback(self.perfil(), "github", self.state("google"))["Location"])

    def test_fallo_del_proveedor_redirige_con_error(self):
        with mock.patch("api.integraciones.oauth_cliente.obtener_perfil", side_effect=oauth_cliente.OAuthError("x")):
            r = self.client.get("/api/auth/oauth/github/callback", {"code": "c", "state": self.state("github")})
        self.assertIn("error=AUTH-04", r["Location"])

    def test_usuario_inactivo_no_obtiene_codigo(self):
        self.crear("baja@ejemplo.com", ["cliente"], activo=False)
        r = self.callback(self.perfil(email="baja@ejemplo.com"))
        self.assertIn("error=AUTH-01", r["Location"])
        self.assertEqual(CodigoOAuth.objects.count(), 0)

    def test_codigo_de_un_solo_uso(self):
        codigo = self.codigo_de(self.callback(self.perfil(email="ana@ejemplo.com")))
        self.assertEqual(self.post("/api/auth/canjear-codigo", {"codigo": codigo}).status_code, 200)
        r = self.post("/api/auth/canjear-codigo", {"codigo": codigo})
        self.assertEqual((r.status_code, r.json()["code"]), (401, "AUTH-03"))

    def test_codigo_vencido_se_rechaza(self):
        codigo = self.codigo_de(self.callback(self.perfil(email="ana@ejemplo.com")))
        CodigoOAuth.objects.update(expira_en=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.post("/api/auth/canjear-codigo", {"codigo": codigo}).status_code, 401)

    def test_los_tres_metodos_entregan_el_mismo_tipo_de_token(self):
        clave = self.post("/api/auth/login", {"email": "ana@ejemplo.com", "password": CLAVE}).json()
        google = self.post("/api/auth/canjear-codigo",
                           {"codigo": self.codigo_de(self.callback(self.perfil(email="ana@ejemplo.com")))}).json()
        github = self.post("/api/auth/canjear-codigo",
                           {"codigo": self.codigo_de(self.callback(self.perfil(id_proveedor="h-9", email="ana@ejemplo.com"), "github"))}).json()
        campos = [set(verificar_como_flask(x["access_token"])) for x in (clave, google, github)]
        self.assertEqual(campos[0], campos[1])
        self.assertEqual(campos[0], campos[2])
        for x in (clave, google, github):
            self.assertEqual(set(x), {"access_token", "refresh_token", "token_type", "expires_in", "usuario"})
