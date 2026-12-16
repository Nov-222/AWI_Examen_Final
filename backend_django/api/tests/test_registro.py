"""HU-02: registrarse como cliente con correo y contrasena."""
from django.contrib.auth.hashers import check_password

from api.models import Usuario, UsuarioRol
from api.repositorios import usuario_repositorio as usuario_repo

from .base import Base, CLAVE, verificar_como_flask

VALIDO = {"nombre": "Luis", "apellido_paterno": "Rojas", "email": "luis@ejemplo.com",
          "telefono": "71234567", "password": "otra-clave-1"}


class Registro(Base):
    def registrar(self, **cambios):
        datos = {**VALIDO, **cambios}
        return self.post("/api/auth/registro", {k: v for k, v in datos.items() if v is not None})

    def test_el_registro_crea_un_usuario_con_rol_cliente_y_deja_la_sesion_iniciada(self):
        r = self.registrar()
        self.assertEqual(r.status_code, 201)
        u = Usuario.objects.get(email="luis@ejemplo.com")
        self.assertEqual(usuario_repo.roles_de(u.id), ["cliente"])
        self.assertTrue(check_password("otra-clave-1", u.password_hash))
        self.assertEqual(verificar_como_flask(r.json()["access_token"])["roles"], ["cliente"])
        self.assertTrue(r.json()["usuario"]["perfil_completo"])

    def test_nadie_puede_elegir_otro_rol_al_registrarse(self):
        for roles in (["administrador"], "administrador", ["cocina", "cliente"]):
            r = self.registrar(email=f"x{len(str(roles))}@ejemplo.com", roles=roles, rol="administrador", activo=False)
            self.assertEqual(r.status_code, 201)
        self.assertEqual(set(UsuarioRol.objects.exclude(usuario=self.cliente).values_list("rol__nombre", flat=True)),
                         {"cliente"})
        self.assertFalse(Usuario.objects.exclude(pk=self.cliente.pk).filter(activo=False).exists())

    def test_nombre_apellido_paterno_correo_telefono_y_clave_son_obligatorios(self):
        for campo in ("nombre", "apellido_paterno", "email", "telefono", "password"):
            for vacio in (None, "", "   "):
                r = self.registrar(**{campo: vacio})
                self.assertEqual((campo, r.status_code), (campo, 400))
                self.assertEqual(r.json()["code"], "VAL-02")
        self.assertEqual(Usuario.objects.count(), 1)

    def test_apellido_materno_y_nit_son_opcionales(self):
        self.assertEqual(self.registrar().status_code, 201)
        u = Usuario.objects.get(email="luis@ejemplo.com")
        self.assertIsNone(u.apellido_materno)
        self.assertIsNone(u.nit)
        r = self.registrar(email="otra@ejemplo.com", apellido_materno="Vaca", nit="1234567")
        self.assertEqual(r.status_code, 201)
        u = Usuario.objects.get(email="otra@ejemplo.com")
        self.assertEqual((u.apellido_materno, u.nit), ("Vaca", "1234567"))

    def test_un_correo_ya_registrado_se_rechaza_con_mensaje_claro(self):
        r = self.registrar(email="ANA@ejemplo.com")  # ana@ejemplo.com ya existe; no distingue mayusculas
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json()["code"], "REG-01")
        self.assertIn("Ya existe una cuenta", r.json()["description"])
        self.assertEqual(Usuario.objects.count(), 1)

    def test_formato_de_correo_clave_y_telefono(self):
        malos = [{"email": "sin-arroba"}, {"password": "corta"}, {"telefono": "12345678"},
                 {"telefono": "7123456"}, {"telefono": "abc"}, {"nombre": "x" * 61}, {"nombre": 5}]
        for cambio in malos:
            self.assertEqual((cambio, self.registrar(**cambio).status_code), (cambio, 400))

    def test_el_telefono_se_guarda_sin_espacios_ni_guiones(self):
        self.registrar(telefono="7123-4567")
        self.assertEqual(Usuario.objects.get(email="luis@ejemplo.com").telefono, "71234567")

    def test_despues_de_registrarse_puede_ingresar_con_su_clave(self):
        self.registrar()
        r = self.post("/api/auth/login", {"email": "luis@ejemplo.com", "password": "otra-clave-1"})
        self.assertEqual(r.status_code, 200)

    def test_el_registro_solo_acepta_post_y_json_valido(self):
        self.assertEqual(self.client.get("/api/auth/registro").status_code, 405)
        r = self.client.post("/api/auth/registro", "no es json", content_type="application/json")
        self.assertEqual(r.status_code, 400)
