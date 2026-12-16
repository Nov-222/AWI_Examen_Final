"""HU-09: cambiar el estado de un pedido."""
import json

from django.utils import timezone

from api.models import Auditoria, DetallePedido, Pedido, Plato

from .base import Base, CLAVE


class Estado(Base):
    def setUp(self):
        super().setUp()
        self.plato = Plato.objects.create(nombre="Sopa de Mani", descripcion="Sopa", precio="30.00")
        self.cocinero = self.crear("coci@ejemplo.com", ["cocina"])

    def pedido(self, estado="pendiente", cantidad=1, modificaciones=None):
        ahora = timezone.now()
        p = Pedido.objects.create(cliente=self.cliente, estado=estado, creado_en=ahora, hora_recojo=ahora,
                                  modificaciones=modificaciones, pagado=True)
        DetallePedido.objects.create(pedido=p, plato=self.plato, cantidad=cantidad, precio_unitario="30.00")
        return p

    def cambiar(self, pedido_id, datos, email="coci@ejemplo.com"):
        token = self.post("/api/auth/login", {"email": email, "password": CLAVE}).json()["access_token"]
        return self.client.patch(f"/api/cocina/pedidos/{pedido_id}/estado", json.dumps(datos),
                                 content_type="application/json", HTTP_AUTHORIZATION=f"Bearer {token}")

    def estado_de(self, pedido):
        return Pedido.objects.get(pk=pedido.pk).estado

    def test_avanza_paso_a_paso_y_queda_en_la_auditoria(self):
        p = self.pedido()
        for nuevo in ("en_preparacion", "preparado", "recogido"):
            self.assertEqual(self.cambiar(p.id, {"estado": nuevo}).status_code, 200, nuevo)
        self.assertIsNotNone(Pedido.objects.get(pk=p.pk).hora_salida)
        filas = list(Auditoria.objects.order_by("id").values_list("usuario_id", "accion", "motivo"))
        self.assertEqual(filas, [(self.cocinero.id, "cambio_estado", m) for m in
                                 ("pendiente->en_preparacion", "en_preparacion->preparado", "preparado->recogido")])
        self.assertFalse(Auditoria.objects.filter(fecha__isnull=True).exists())

    def test_otras_transiciones_responden_422_y_no_cambian_nada(self):
        for actual, nuevo in (("pendiente", "preparado"), ("pendiente", "recogido"), ("preparado", "pendiente"),
                              ("preparado", "no_recogido"), ("reembolsado", "preparado"),
                              ("no_recogido", "recogido"), ("pendiente", "cualquiera")):
            p = self.pedido(estado=actual)
            r = self.cambiar(p.id, {"estado": nuevo})
            self.assertEqual((r.status_code, r.json()["code"]), (422, "PED-04"), (actual, nuevo))
            self.assertEqual(self.estado_de(p), actual)
        self.assertFalse(Auditoria.objects.exists())

    def test_rn_01_no_se_cambian_las_modificaciones_de_un_pedido_enviado(self):
        """RN-01: las modificaciones solo se escriben al crear el pedido."""
        p = self.pedido(modificaciones="Sin aji")
        r = self.cambiar(p.id, {"estado": "en_preparacion", "modificaciones": "Con aji"})
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-01"))
        p.refresh_from_db()
        self.assertEqual((p.estado, p.modificaciones), ("pendiente", "Sin aji"))

    def test_rn_10_un_pedido_recogido_no_se_modifica(self):
        """RN-10: un pedido recogido no cambia de estado."""
        p = self.pedido(estado="recogido")
        r = self.cambiar(p.id, {"estado": "preparado"})
        self.assertEqual((r.status_code, r.json()["code"]), (422, "RN-10"))
        self.assertEqual(self.estado_de(p), "recogido")

    def test_rn_16_avisa_sin_bloquear_cuando_se_pasa_de_6_platos(self):
        """RN-16: con 5 y 6 platos en preparacion no avisa; al llegar a 7 avisa y deja avanzar."""
        for cantidad in (5, 1):
            r = self.cambiar(self.pedido(cantidad=cantidad).id, {"estado": "en_preparacion"})
            self.assertIsNone(r.json()["advertencia"])
        p = self.pedido()
        r = self.cambiar(p.id, {"estado": "en_preparacion"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("7 platos", r.json()["advertencia"])
        self.assertEqual(self.estado_de(p), "en_preparacion")

    def test_rn_16_un_solo_pedido_grande_tambien_avisa(self):
        """RN-16: un pedido de 10 platos avisa aunque la cocina este vacia."""
        r = self.cambiar(self.pedido(cantidad=10).id, {"estado": "en_preparacion"})
        self.assertIn("10 platos", r.json()["advertencia"])

    def test_sin_estado_400_y_pedido_inexistente_404(self):
        self.assertEqual(self.cambiar(self.pedido().id, {}).status_code, 400)
        self.assertEqual(self.cambiar(99999, {"estado": "preparado"}).status_code, 404)

    def test_sin_sesion_401_y_un_cliente_403(self):
        p = self.pedido()
        self.assertEqual(self.client.patch(f"/api/cocina/pedidos/{p.id}/estado").status_code, 401)
        self.assertEqual(self.cambiar(p.id, {"estado": "en_preparacion"}, "ana@ejemplo.com").status_code, 403)
        self.assertEqual(self.estado_de(p), "pendiente")
