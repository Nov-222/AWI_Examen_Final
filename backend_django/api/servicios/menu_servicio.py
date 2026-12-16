"""Menu que ve el cliente (HU-04)."""
from zoneinfo import ZoneInfo

from django.utils import timezone

from .. import reglas
from ..repositorios import menu_repositorio as menu_repo
from . import cuenta_servicio

ZONA = ZoneInfo("America/La_Paz")


def hoy():
    return timezone.now().astimezone(ZONA).date()


def ver_menu(usuario_id, nombre, orden, pagina, tamano):
    cuenta_servicio.exigir_perfil_completo(usuario_id)
    abierto = reglas.local_acepta_pedidos(menu_repo.local_abierto())  # RN-13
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
            "count": total, "page": pagina, "page_size": tamano}
