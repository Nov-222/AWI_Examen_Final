"""HU-02: completar el telefono tras entrar por primera vez con Google o GitHub."""
import json

from api.comun import tokens
from api.comun.errores import ApiError
from api.models import Usuario
from api.repositorios import usuario_repositorio as usuario_repo
from api.servicios import cuenta_servicio

from .base import Base


class Perfil(Base):
    def setUp(self):
        super().setUp()
        # Asi nace quien entra por primera vez con Google o GitHub (HU-01): sin telefono.
        self.nuevo = usuario_repo.crear_cliente("Nora", "Rios", "nora@gmail.com", "")

    def patch(self, datos, usuario=None, token=None):
        usuario = usuario or self.nuevo
        token = token or tokens.crear_acceso(usuario.id, usuario.email, usuario_repo.roles_de(usuario.id))
        return self.client.patch("/api/cuenta/perfil", json.dumps(datos), content_type="application/json",
                                 HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_completar_el_telefono_guarda_el_dato_y_marca_el_perfil_completo(self):
        r = self.patch({"telefono": "6 123 4567"})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["usuario"]["perfil_completo"])
        self.nuevo.refresh_from_db()
        self.assertEqual(self.nuevo.telefono, "61234567")

    def test_el_telefono_es_obligatorio_y_con_formato_valido(self):
        for datos in ({}, {"telefono": ""}, {"telefono": "123"}, {"telefono": "5123456 7"}):
            self.assertEqual((datos, self.patch(datos).status_code), (datos, 400))
        self.nuevo.refresh_from_db()
        self.assertEqual(self.nuevo.telefono, "")

    def test_si_el_proveedor_no_dio_el_apellido_paterno_tambien_se_pide(self):
        sin_apellido = usuario_repo.crear_cliente("Rita", "", "rita@gmail.com", "")
        self.assertEqual(self.patch({"telefono": "71234567"}, sin_apellido).status_code, 400)
        r = self.patch({"telefono": "71234567", "apellido_paterno": " Quiroga "}, sin_apellido)
        self.assertEqual(r.status_code, 200)
        sin_apellido.refresh_from_db()
        self.assertEqual(sin_apellido.apellido_paterno, "Quiroga")

    def test_con_apellido_paterno_ya_guardado_el_cuerpo_no_lo_cambia(self):
        self.patch({"telefono": "71234567", "apellido_paterno": "Otro"})
        self.nuevo.refresh_from_db()
        self.assertEqual(self.nuevo.apellido_paterno, "Rios")

    def test_sin_token_o_con_token_invalido_responde_401(self):
        r = self.client.patch("/api/cuenta/perfil", json.dumps({"telefono": "71234567"}), content_type="application/json")
        self.assertEqual((r.status_code, r.json()["code"]), (401, "AUTH-05"))
        self.assertEqual(self.patch({"telefono": "71234567"}, token="basura").status_code, 401)
        refresco, _, _ = tokens.crear_refresco(self.nuevo.id)
        self.assertEqual(self.patch({"telefono": "71234567"}, token=refresco).status_code, 401)

    def test_quien_no_es_cliente_responde_403(self):
        solo_finanzas = self.crear("fin@ejemplo.com", ["finanzas"])
        r = self.patch({"telefono": "71234567"}, solo_finanzas)
        self.assertEqual((r.status_code, r.json()["code"]), (403, "AUTH-06"))

    def test_solo_se_modifica_la_cuenta_del_token_aunque_el_cuerpo_nombre_a_otra(self):
        r = self.patch({"telefono": "71234567", "usuario_id": self.cliente.id, "email": "otro@x.com",
                        "roles": ["administrador"], "activo": False})
        self.assertEqual(r.status_code, 200)
        self.cliente.refresh_from_db(); self.nuevo.refresh_from_db()
        self.assertEqual(self.cliente.telefono, "70000000")  # intacto
        self.assertEqual((self.nuevo.email, self.nuevo.activo), ("nora@gmail.com", True))
        self.assertEqual(usuario_repo.roles_de(self.nuevo.id), ["cliente"])

    def test_un_usuario_inactivo_con_token_vigente_no_puede_completar(self):
        Usuario.objects.filter(pk=self.nuevo.pk).update(activo=False)
        self.assertEqual(self.patch({"telefono": "71234567"}).status_code, 401)

    def test_exigir_perfil_completo_bloquea_a_quien_no_tiene_telefono(self):
        with self.assertRaises(ApiError) as e:
            cuenta_servicio.exigir_perfil_completo(self.nuevo.id)
        self.assertEqual((e.exception.status, e.exception.code), (403, "PERFIL-01"))
        cuenta_servicio.exigir_perfil_completo(self.cliente.id)  # con telefono, pasa
        self.patch({"telefono": "71234567"})
        cuenta_servicio.exigir_perfil_completo(self.nuevo.id)

    def test_login_informa_si_el_perfil_esta_incompleto(self):
        self.crear("sintel@ejemplo.com", ["cliente"], telefono="")
        r = self.post("/api/auth/login", {"email": "sintel@ejemplo.com", "password": "Clave-segura-123"})
        self.assertFalse(r.json()["usuario"]["perfil_completo"])
