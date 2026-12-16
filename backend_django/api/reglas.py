"""Reglas de negocio: una funcion por regla (ARTEFACTO.md, seccion 5)."""
from datetime import timedelta

from .comun.errores import ApiError

MINUTOS_MINIMOS_RECOJO = 30
MAX_CARACTERES_MODIFICACIONES = 300
PLATOS_ADVERTENCIA = 6
ESTADOS_QUE_IMPIDEN_CERRAR = ("pendiente", "en_preparacion")
ESTADO_AL_CERRAR = "no_recogido"  # RN-08: en que se convierte un pedido preparado al cerrar
TRANSICIONES_COCINA = {"pendiente": "en_preparacion", "en_preparacion": "preparado", "preparado": "recogido"}
ROLES_QUE_GESTIONAN_PLATOS = ("cocina", "administrador")  # RN-03


# RN-01: un pedido solo admite modificaciones al momento de hacerlo; una vez enviado no se puede cambiar.
# Origen: HU-05, HU-06, HU-09. Las modificaciones se escriben una sola vez, al crear el pedido (HU-06):
# no existe ningun endpoint que las cambie. Aqui solo se fija su largo maximo (constante de arriba).
# Prueba: tests/test_pedido.py::test_rn_01_...


# RN-03: solo cocina o el administrador habilitan o deshabilitan un plato, en cualquier momento.
# Origen: HU-11. Se exige en las rutas con @requiere_sesion(roles=ROLES_QUE_GESTIONAN_PLATOS) (constante de arriba):
# otro rol recibe 403 "AUTH-06". "En cualquier momento" es con el local abierto o cerrado, sin otra condicion.
# Prueba: tests/test_plato.py::test_rn_03_...


# RN-04: un plato deshabilitado no se puede pedir; lo ya confirmado continua.
# Origen: HU-04, HU-06, HU-11. En el menu se informa; al comprar (HU-06) responde 422 "RN-04".
# Prueba: tests/test_menu.py::test_rn_04_..., tests/test_pedido.py::test_rn_04_..., tests/test_plato.py::test_rn_04_...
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


# RN-07: no se cierra el local con pedidos pendientes o en preparacion.
# Origen: HU-10. Responde 422 "RN-07" e indica cuantos hay. Prueba: tests/test_local.py::test_rn_07_...
def exigir_sin_pedidos_en_curso(pedido_ids):
    if pedido_ids:
        numeros = ", ".join(str(i) for i in pedido_ids[:10]) + ("…" if len(pedido_ids) > 10 else "")
        raise ApiError(422, "RN-07", f"No se puede cerrar: hay {len(pedido_ids)} pedidos sin terminar (n.º {numeros}).")


# RN-09: al abrir, los platos deshabilitados siguen asi hasta que se confirme su habilitacion.
# Origen: HU-10. Solo se habilitan los confirmados. Prueba: tests/test_local.py::test_rn_09_...
def platos_a_habilitar(deshabilitados, confirmados):
    return [i for i in deshabilitados if i in confirmados]


# RN-15: las porciones del dia solo se registran o cambian con el local cerrado.
# Origen: HU-12. Responde 422 "RN-15". Prueba: tests/test_porcion.py::test_rn_15_...
def exigir_local_cerrado_para_porciones(local_abierto):
    if local_abierto:
        raise ApiError(422, "RN-15", "Las porciones solo se pueden cambiar con el local cerrado.")
