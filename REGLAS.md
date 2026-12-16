# Reglas de negocio

En la columna Origen, una cita directa indica que la respuesta respalda la regla.
"Relacionada con" indica que la regla se dedujo a partir de esa respuesta.

Hay 14 reglas activas: 13 implementadas y RN-11 pendiente.

- Las reglas y sus valores configurables están en `backend_django/api/reglas.py`, excepto el
  máximo de platos por pedido (RN-02), que se guarda en la tabla `configuracion`.
- Las pruebas están en `backend_django/api/tests/`.
- Las respuestas de error tienen la forma `{"code": "...", "description": "..."}`.

Para ejecutar las pruebas:

```bash
docker compose exec backend_django python manage.py test --settings=config.settings_test
```

| N.º | Regla | Origen | Cómo se valida | Respuesta de la API | Prueba |
|---|---|---|---|---|---|
| RN-01 | Un pedido solo admite modificaciones al momento de hacerlo; una vez enviado no se puede cambiar. | Entrevista 2: P7 y P11 | No hay endpoint para editar modificaciones. Al cambiar el estado, se rechaza si la petición las incluye (`exigir_modificaciones_sin_cambios`). Máximo 300 caracteres al comprar | `PATCH /api/cocina/pedidos/<id>/estado`: 422 `RN-01`. `POST /api/pedidos` con más de 300 caracteres: 400 | `test_estado.py::test_rn_01_no_se_cambian_las_modificaciones_de_un_pedido_enviado`<br>`test_pedido.py::test_rn_01_las_modificaciones_se_guardan_al_crear_y_tienen_limite` |
| RN-02 | El administrador define el máximo de platos por pedido según el flujo del negocio. | Relacionada con Entrevista 1: P12 | Se suman las cantidades y se comparan con `configuracion.max_platos_pedido` (`exigir_maximo_de_platos`) | `POST /api/pedidos`: 422 `RN-02`. `GET /api/menu` entrega `max_platos_pedido` | `test_pedido.py::test_rn_02_mas_platos_que_el_maximo_responde_422`<br>`test_carrito.py::test_rn_02_el_menu_entrega_el_maximo_configurado` |
| RN-03 | Solo cocina o el administrador pueden habilitar o deshabilitar un plato, en cualquier momento. | Entrevista 2: P9 | La ruta exige uno de los roles de `ROLES_QUE_GESTIONAN_PLATOS` | `PATCH /api/cocina/platos/<id>`: 200; otro rol, 403 `AUTH-06`; sin sesión, 401 | `test_plato.py::test_rn_03_cocina_y_administrador_cambian_el_estado_de_un_plato`<br>`test_plato.py::test_rn_03_otros_roles_reciben_403_y_sin_sesion_401` |
| RN-04 | Un plato deshabilitado no se puede pedir, pero los pedidos ya confirmados continúan. | Entrevista 2: P9 | Se revisa `plato.habilitado` al mostrar el menú y al comprar (`exigir_plato_pedible`) | `POST /api/pedidos`: 422 `RN-04`. `GET /api/menu`: `se_puede_agregar: false` | `test_pedido.py::test_rn_04_un_plato_deshabilitado_responde_422`<br>`test_menu.py::test_rn_04_un_plato_deshabilitado_no_se_puede_agregar`<br>`test_plato.py::test_rn_04_los_pedidos_ya_confirmados_continuan` |
| RN-05 | La hora de recojo debe ser al menos 30 minutos después de crear el pedido. | Entrevista 2: P10; Entrevista 3: P8 | La hora de recojo se compara con la hora actual de La Paz más `MINUTOS_MINIMOS_RECOJO` (`exigir_hora_de_recojo`) | `POST /api/pedidos`: 422 `RN-05`. `GET /api/menu` entrega `hora_minima_recojo` | `test_pedido.py::test_rn_05_rechaza_recojo_antes_de_30_minutos`<br>`test_carrito.py::test_rn_05_la_hora_minima_es_30_minutos_despues` |
| RN-07 | El local no se puede cerrar mientras haya pedidos en estado "Pendiente" o "En preparación". | Relacionada con Entrevista 1: P8 y Entrevista 3: P5 | Antes de cerrar se buscan pedidos en `ESTADOS_QUE_IMPIDEN_CERRAR` (`exigir_sin_pedidos_en_curso`) | `POST /api/cocina/local/cerrar`: 422 `RN-07`, con la cantidad y los números de pedido | `test_local.py::test_rn_07_no_se_cierra_con_pedidos_sin_terminar` |
| RN-08 | El cierre del local es manual. Al cerrarlo, los pedidos en estado "Preparado" pasan a "No recogido". | Relacionada con Entrevista 3: P5 | El cierre cambia los pedidos `preparado` a `ESTADO_AL_CERRAR` en la misma transacción y lo registra en auditoría | `POST /api/cocina/local/cerrar`: 200 con `no_recogidos` | `test_local.py::test_rn_08_al_cerrar_los_preparados_pasan_a_no_recogido` |
| RN-09 | Al abrir el local, los platos deshabilitados siguen así hasta que cocina o el administrador confirme si se habilitan. | Relacionada con Entrevista 2: P9 | Al abrir solo se habilitan los platos confirmados (`platos_a_habilitar`) | `POST /api/cocina/local/abrir`: 200 con `habilitados` | `test_local.py::test_rn_09_los_deshabilitados_siguen_asi_si_no_se_confirman` |
| RN-10 | Un pedido "Recogido" no se puede modificar; con un reembolso total pasa a "Reembolsado" y con uno parcial sigue "Recogido". | Relacionada con Entrevista 1: P14 y Entrevista 3: P7 | Antes de cambiar el estado se rechaza si es `recogido` (`exigir_pedido_modificable`). El paso a `reembolsado` llega con HU-19 | `PATCH /api/cocina/pedidos/<id>/estado`: 422 `RN-10` | `test_estado.py::test_rn_10_un_pedido_recogido_no_se_modifica` |
| RN-11 | Solo el administrador puede reembolsar un pedido "Preparado", "Recogido" o "No recogido", cuando el cliente se comunica directamente con él, y debe registrar el motivo y el monto. El pago es simulado: el sistema registra el reembolso, pero la devolución del dinero ocurre fuera de él. | Relacionada con Entrevista 1: P14 y Entrevista 3: P4 | **Pendiente (HU-19).** Sin implementar | Sin endpoint todavía | Pendiente |
| RN-13 | No se aceptan pedidos con el local cerrado. | Entrevista 1: P4 | Se revisa `configuracion.local_abierto` al mostrar el menú y al comprar (`exigir_local_abierto`) | `POST /api/pedidos`: 422 `RN-13`. `GET /api/menu`: `local_abierto: false` | `test_pedido.py::test_rn_13_con_el_local_cerrado_responde_422`<br>`test_menu.py::test_rn_13_con_el_local_cerrado_no_se_puede_agregar_nada` |
| RN-14 | No se puede pedir de un plato más porciones que las disponibles en el día. | Relacionada con Entrevista 2: P2 y P8 | Las porciones se reservan en la misma transacción que crea el pedido; si no alcanzan, no se guarda nada (`exigir_porciones`) | `POST /api/pedidos`: 422 `RN-14` | `test_pedido.py::test_rn_14_sin_porciones_suficientes_responde_422_y_no_reserva_nada`<br>`test_pedido.py::test_rn_14_se_puede_pedir_justo_lo_que_queda` |
| RN-15 | Las porciones disponibles del día solo se pueden registrar o cambiar con el local cerrado. | Relacionada con Entrevista 1: P7 | Se bloquea la configuración y se revisa que el local esté cerrado (`exigir_local_cerrado_para_porciones`) | `PATCH /api/cocina/porciones/<plato_id>`: 422 `RN-15` | `test_porcion.py::test_rn_15_con_el_local_abierto_responde_422` |
| RN-16 | Al pasar un pedido a "En preparación", si ya hay más de 6 platos en preparación, la cocina ve una advertencia. No se bloquea el cambio. | Entrevista 2: P5 | Al pasar a `en_preparacion` se cuentan los platos en preparación y se comparan con `PLATOS_ADVERTENCIA` (`advertencia_de_cocina`) | `PATCH /api/cocina/pedidos/<id>/estado`: 200 con `advertencia`; no bloquea | `test_estado.py::test_rn_16_avisa_sin_bloquear_cuando_se_pasa_de_6_platos`<br>`test_estado.py::test_rn_16_un_solo_pedido_grande_tambien_avisa` |

## Reglas descartadas

| N.º | Regla | Motivo |
|---|---|---|
| (antigua RN-06) | La cocina puede tener como máximo 6 platos en preparación a la vez, con bloqueo. | La cocinera mencionó 6 platos a la vez (Entrevista 2: P5), pero la cocina lo maneja a mano: de un pedido de 13 platos pueden estar preparados 12 mientras otro pedido de 2 pasa a preparación. Un bloqueo frenaría pedidos grandes. Se conservó como advertencia (RN-16). |
| RN-06 | El total del pedido es la suma de sus platos, sin descuentos. | Es una definición, no una restricción: el total se calcula y nadie puede incumplirlo. Queda documentado en el modelo de datos |
| RN-12 | El pago de un pedido "No recogido" cuenta como ingreso. Solo se reembolsa si el dueño lo autoriza. | El cálculo de ingresos es parte de los reportes, no una restricción. La autorización del dueño no se puede comprobar en el sistema y el reembolso ya lo cubre RN-11 |
| RN-17 | Un pedido "Reembolsado" no cuenta como ingreso. En un reembolso parcial se descuenta el monto reembolsado. | Describe cómo se calcula una métrica de Finanzas, no qué se permite hacer. El cálculo se conserva en el modelo de datos y en las vistas de Finanzas |