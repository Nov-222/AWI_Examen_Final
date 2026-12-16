"""Reglas de negocio: una funcion por regla (ARTEFACTO.md, seccion 5)."""
from datetime import timedelta

from .comun.errores import ApiError

MINUTOS_MINIMOS_RECOJO = 30
MAX_CARACTERES_MODIFICACIONES = 300
PLATOS_ADVERTENCIA = 6
TRANSICIONES_COCINA = {"pendiente": "en_preparacion", "en_preparacion": "preparado", "preparado": "recogido"}


# RN-01: un pedido solo admite modificaciones al momento de hacerlo; una vez enviado no se puede cambiar.
# Origen: HU-05, HU-06, HU-09. Las modificaciones se escriben una sola vez, al crear el pedido (HU-06):
# no existe ningun endpoint que las cambie. Aqui solo se fija su largo maximo (constante de arriba).
# Prueba: tests/test_pedido.py::test_rn_01_...


# RN-04: un plato deshabilitado no se puede pedir; lo ya confirmado continua.
# Origen: HU-04, HU-06, HU-11. En el menu se informa; al comprar (HU-06) responde 422 "RN-04".
# Prueba: tests/test_menu.py::test_rn_04_..., tests/test_pedido.py::test_rn_04_...
def plato_se_puede_pedir(habilitado):
    return bool(habilitado)


def exigir_plato_pedible(plato):
    if not plato_se_puede_pedir(plato.habilitado):
        raise ApiError(422, "RN-04", f"«{plato.nombre}» ya no está disponible. Quítalo del carrito.")


# RN-13: no se aceptan pedidos con el local cerrado.
# Origen: HU-04, HU-06, HU-10. En el menu se informa; al comprar (HU-06) responde 422 "RN-13".
# Prueba: tests/test_menu.py::test_rn_13_..., tests/test_pedido.py::test_rn_13_...
def local_acepta_pedidos(local_abierto):
    return bool(local_abierto)


def exigir_local_abierto(local_abierto):
    if not local_acepta_pedidos(local_abierto):
        raise ApiError(422, "RN-13", "El local está cerrado: por ahora no se aceptan pedidos.")


# RN-05: la hora de recojo es al menos 30 minutos despues de crear el pedido.
# Origen: HU-05, HU-06. En el menu se entrega la hora minima; al comprar (HU-06) responde 422 "RN-05".
# Prueba: tests/test_carrito.py::test_rn_05_..., tests/test_pedido.py::test_rn_05_...
def hora_minima_recojo(ahora):
    return ahora + timedelta(minutes=MINUTOS_MINIMOS_RECOJO)


def exigir_hora_de_recojo(hora_recojo, ahora):
    if hora_recojo < hora_minima_recojo(ahora):
        raise ApiError(422, "RN-05", f"La hora de recojo debe ser al menos {MINUTOS_MINIMOS_RECOJO} minutos "
                                     "después de hacer el pedido. Elige una hora más tarde.")


# RN-02: el administrador define el maximo de platos por pedido (sale de `configuracion`).
# Origen: HU-05, HU-06, HU-17. Al comprar (HU-06) responde 422 "RN-02".
# Prueba: tests/test_carrito.py::test_rn_02_..., tests/test_pedido.py::test_rn_02_...
def exigir_maximo_de_platos(unidades, maximo):
    if unidades > maximo:
        raise ApiError(422, "RN-02", f"El máximo por pedido es de {maximo} platos y pediste {unidades}.")


# RN-14: no se piden de un plato mas porciones que las disponibles del dia.
# Origen: HU-06, HU-12. `se_reservo` es el resultado de la reserva atomica (ARTEFACTO.md, seccion 9):
# False si no alcanzaban las porciones. Responde 422 "RN-14".
# Prueba: tests/test_pedido.py::test_rn_14_...
def exigir_porciones(se_reservo, plato):
    if not se_reservo:
        raise ApiError(422, "RN-14", f"No quedan suficientes porciones de «{plato.nombre}».")


# RN-01 (cocina): las modificaciones de un pedido enviado no se cambian.
# Origen: HU-09. Responde 422 "RN-01". Prueba: tests/test_estado.py::test_rn_01_...
def exigir_modificaciones_sin_cambios(datos):
    if "modificaciones" in datos:
        raise ApiError(422, "RN-01", "Las modificaciones de un pedido enviado no se pueden cambiar.")


# RN-10: un pedido recogido no se modifica (solo admite el reembolso de HU-19).
# Origen: HU-09, HU-19. Responde 422 "RN-10". Prueba: tests/test_estado.py::test_rn_10_...
def exigir_pedido_modificable(estado):
    if estado == "recogido":
        raise ApiError(422, "RN-10", "Un pedido recogido ya no se puede modificar.")


def transicion_de_cocina_permitida(anterior, nuevo):
    """Solo se avanza un paso (ARTEFACTO.md, seccion 8). no_recogido y reembolsado no salen de aqui."""
    return TRANSICIONES_COCINA.get(anterior) == nuevo


# RN-16: advertencia si, contando el pedido que entra, hay mas de 6 platos en preparacion, sin bloquear.
# Origen: HU-09. Respuesta: 200 con "advertencia". Prueba: tests/test_estado.py::test_rn_16_...
def advertencia_de_cocina(platos_en_preparacion):
    if platos_en_preparacion > PLATOS_ADVERTENCIA:
        return f"Hay {platos_en_preparacion} platos en preparación (más de {PLATOS_ADVERTENCIA})."
    return None
