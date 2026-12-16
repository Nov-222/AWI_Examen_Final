"""Reglas de negocio: una funcion por regla (ARTEFACTO.md, seccion 5)."""


# RN-04: un plato deshabilitado no se puede pedir; lo ya confirmado continua.
# Origen: HU-04, HU-06, HU-11. En el menu se informa; al comprar (HU-06) responde 422 "RN-04".
# Prueba: tests/test_menu.py::test_rn_04_...
def plato_se_puede_pedir(habilitado):
    return bool(habilitado)


# RN-13: no se aceptan pedidos con el local cerrado.
# Origen: HU-04, HU-06, HU-10. En el menu se informa; al comprar (HU-06) responde 422 "RN-13".
# Prueba: tests/test_menu.py::test_rn_13_...
def local_acepta_pedidos(local_abierto):
    return bool(local_abierto)
