"""HU-10: abrir y cerrar el local."""
from datetime import timedelta

from django.utils import timezone

from api.models import Auditoria, Configuracion, Pedido, Plato

from .base import Base, CLAVE


class Local(Base):
    def setUp(self):
        super().setUp()
        Configuracion.objects.create(id=1, local_abierto=False, max_platos_pedido=10)
        self.cocinero = self.crear("coci@ejemplo.com", ["cocina"])
        self.sopa = Plato.objects.create(nombre="Sopa de Mani", precio="30.00", habilitado=False)
        self.pique = Plato.objects.create(nombre="Pique Macho", precio="50.00", habilitado=False)

    def token(self, email="coci@ejemplo.com"):
        return self.post("/api/auth/login", {"email": email, "password": CLAVE}).json()["access_token"]

    def enviar(self, accion, datos=None, email="coci@ejemplo.com"):
        return self.client.post(f"/api/cocina/local/{accion}", datos or {}, content_type="application/json",
                                HTTP_AUTHORIZATION=f"Bearer {self.token(email)}")

    def pedido(self, estado, dias=0):
        momento = timezone.now() - timedelta(days=dias)
        return Pedido.objects.create(cliente=self.cliente, estado=estado, creado_en=momento,
                                     hora_recojo=momento, pagado=True)

    def abierto(self):
        return Configuracion.objects.get(pk=1).local_abierto

    def test_abrir_y_cerrar_quedan_en_la_auditoria(self):
        self.assertEqual(self.enviar("abrir").status_code, 200)
        self.assertTrue(self.abierto())
        self.assertEqual(self.enviar("cerrar").status_code, 200)
        self.assertFalse(self.abierto())
        self.assertEqual(list(Auditoria.objects.order_by("id").values_list("usuario_id", "accion")),
                         [(self.cocinero.id, "abrir_local"), (self.cocinero.id, "cerrar_local")])

    def test_abrir_o_cerrar_dos_veces_responde_422(self):
        self.assertEqual(self.enviar("cerrar").json()["code"], "LOC-02")
        self.enviar("abrir")
        self.assertEqual(self.enviar("abrir").json()["code"], "LOC-01")

    def test_rn_07_no_se_cierra_con_pedidos_sin_terminar(self):
        """RN-07: cuenta pendientes y en preparacion, incluso de dias anteriores."""
        self.enviar("abrir")
        self.pedido("pendiente")
        self.pedido("en_preparacion", dias=1)
        listo = self.pedido("preparado")
        r = self.enviar("cerrar")
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-07"))
        self.assertIn("hay 2 pedidos", r.json()["description"])
        self.assertTrue(self.abierto())
        self.assertEqual(Pedido.objects.get(pk=listo.pk).estado, "preparado")

    def test_rn_08_al_cerrar_los_preparados_pasan_a_no_recogido(self):
        """RN-08: en la misma operacion y con auditoria."""
        self.enviar("abrir")
        listo, recogido = self.pedido("preparado"), self.pedido("recogido")
        self.assertEqual(self.enviar("cerrar").json()["no_recogidos"], 1)
        self.assertEqual(Pedido.objects.get(pk=listo.pk).estado, "no_recogido")
        self.assertEqual(Pedido.objects.get(pk=recogido.pk).estado, "recogido")
        self.assertEqual(Auditoria.objects.get(accion="cambio_estado").motivo, "preparado->no_recogido")

    def test_rn_09_los_deshabilitados_siguen_asi_si_no_se_confirman(self):
        """RN-09: al abrir solo se habilitan los platos confirmados."""
        self.assertEqual(self.enviar("abrir", {"habilitar": [self.sopa.id]}).json()["habilitados"], 1)
        self.assertEqual((Plato.objects.get(pk=self.sopa.pk).habilitado, Plato.objects.get(pk=self.pique.pk).habilitado),
                         (True, False))

    def test_lista_mal_formada_responde_400(self):
        self.assertEqual(self.enviar("abrir", {"habilitar": "todos"}).status_code, 400)
        self.assertFalse(self.abierto())

    def test_solo_cocina_abre_o_cierra(self):
        self.assertEqual(self.client.post("/api/cocina/local/abrir").status_code, 401)
        for accion in ("abrir", "cerrar"):
            self.assertEqual(self.enviar(accion, email="ana@ejemplo.com").status_code, 403)
        self.assertFalse(self.abierto())
