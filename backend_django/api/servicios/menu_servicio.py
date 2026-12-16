"""Menu que ve el cliente (HU-04)."""
from datetime import timedelta
from zoneinfo import ZoneInfo

from django.utils import timezone

from .. import reglas
from ..repositorios import menu_repositorio as menu_repo
from . import cuenta_servicio

ZONA = ZoneInfo("America/La_Paz")


def hoy():
    return timezone.now().astimezone(ZONA).date()


def hora_minima_de_hoy(ahora):
    """"HH:MM" en La Paz, redondeada hacia arriba al minuto; None si ya no queda hora en el dia."""
    local = ahora.astimezone(ZONA)
    minima = reglas.hora_minima_recojo(local)  # RN-05
    if minima.second or minima.microsecond:
        minima = minima.replace(second=0, microsecond=0) + timedelta(minutes=1)
    return minima.strftime("%H:%M") if minima.date() == local.date() else None


def ver_menu(usuario_id, nombre, orden, pagina, tamano):
    cuenta_servicio.exigir_perfil_completo(usuario_id)
    config = menu_repo.configuracion()
    abierto = reglas.local_acepta_pedidos(config is not None and config.local_abierto)  # RN-13
    platos, total = menu_repo.listar_platos(nombre, orden, (pagina - 1) * tamano, tamano)
    fecha = hoy()
    porciones = menu_repo.porciones_disponibles([p.id for p in platos], fecha)

    resultados = []
    for p in platos:
        habilitado = reglas.plato_se_puede_pedir(p.habilitado)  # RN-04
        libres = porciones.get(p.id, 0)
        resultados.append({
            "id": p.id,
            "nombre": p.nombre,
            "descripcion": p.descripcion or "",
            "precio": f"{p.precio:.2f}",
            "habilitado": habilitado,
            "porciones_disponibles": libres,
            "se_puede_agregar": abierto and habilitado and libres > 0,  # RN-04, RN-13
        })
    return {"local_abierto": abierto, "fecha": fecha.isoformat(), "results": resultados,
            "count": total, "page": pagina, "page_size": tamano,
            "max_platos_pedido": config.max_platos_pedido if config else None,  # RN-02
            "hora_minima_recojo": hora_minima_de_hoy(timezone.now())}  # RN-05
