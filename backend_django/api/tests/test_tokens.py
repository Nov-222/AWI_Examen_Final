"""Verificacion del token JWT: lo que debe aceptar y rechazar."""
from datetime import timedelta

import jwt
from django.conf import settings
from django.test import TestCase
from django.utils import timezone

from api.comun import tokens


class VerificacionDelToken(TestCase):
    def base(self, **cambios):
        ahora = timezone.now()
        d = {"sub": "1", "username": "a", "roles": ["cliente"], "iat": ahora,
             "exp": ahora + timedelta(minutes=5), "iss": settings.JWT_ISSUER}
        d.update(cambios)
        return {k: v for k, v in d.items() if v is not None}

    def firmar(self, payload, clave=None, alg="HS256"):
        return jwt.encode(payload, clave or settings.JWT_SECRET_KEY, algorithm=alg)

    def test_acepta_un_token_bien_formado(self):
        tokens.verificar_acceso(self.firmar(self.base()))

    def test_rechaza_vencido_clave_ajena_emisor_ajeno_y_claims_faltantes(self):
        malos = [
            self.firmar(self.base(exp=timezone.now() - timedelta(minutes=1))),
            self.firmar(self.base(), clave="otra-clave-distinta-de-largo-suficiente-12345"),
            self.firmar(self.base(iss="otro")),
            self.firmar(self.base(sub=None)),
            self.firmar(self.base(iat=None)),
            self.firmar(self.base(exp=None)),
            self.firmar(self.base(iss=None)),
        ]
        for t in malos:
            with self.assertRaises(tokens.TokenInvalido):
                tokens.verificar_acceso(t)

    def test_rechaza_alg_none_y_otro_algoritmo(self):
        sin_firma = jwt.encode(self.base(), None, algorithm="none")
        otro = self.firmar(self.base(), alg="HS512")
        for t in (sin_firma, otro):
            with self.assertRaises(tokens.TokenInvalido):
                tokens.verificar_acceso(t)
