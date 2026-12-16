"""Consultas y escrituras del ingreso: identidades externas, sesiones de refresco y codigos de un solo uso."""
import hashlib

from django.db import transaction
from django.utils import timezone

from ..models import CodigoOAuth, Identidad, TokenRefresco


def buscar_usuario_por_identidad(proveedor, id_proveedor):
    ident = Identidad.objects.select_related("usuario").filter(proveedor=proveedor, id_proveedor=id_proveedor).first()
    return ident.usuario if ident else None


def vincular_identidad(usuario, proveedor, id_proveedor):
    Identidad.objects.create(usuario=usuario, proveedor=proveedor, id_proveedor=id_proveedor)


def guardar_refresco(jti, usuario_id, expira_en):
    TokenRefresco.objects.create(jti=jti, usuario_id=usuario_id, expira_en=expira_en)


def refresco_vigente(jti):
    return TokenRefresco.objects.filter(jti=jti, revocado=False, expira_en__gt=timezone.now()).exists()


def revocar_refresco(jti):
    return TokenRefresco.objects.filter(jti=jti).update(revocado=True)


def _hash(codigo):
    return hashlib.sha256(codigo.encode()).hexdigest()


def guardar_codigo(codigo, usuario_id, expira_en):
    CodigoOAuth.objects.create(codigo_hash=_hash(codigo), usuario_id=usuario_id, expira_en=expira_en)


def consumir_codigo(codigo):
    """Devuelve el id del usuario del codigo y lo borra; None si no existe, vencio o ya se uso."""
    h = _hash(codigo)
    with transaction.atomic():
        fila = CodigoOAuth.objects.filter(codigo_hash=h, expira_en__gt=timezone.now()).first()
        if fila is None or CodigoOAuth.objects.filter(pk=h).delete()[0] != 1:
            return None
        return fila.usuario_id
