# Reglas de negocio

En la columna Origen, una cita directa indica que la respuesta respalda la regla.
"Relacionada con" indica que la regla se dedujo a partir de esa respuesta.

| N.º | Regla | Origen |
|---|---|---|
| RN-01 | Un pedido solo admite modificaciones al momento de hacerlo; una vez enviado no se puede cambiar. | Entrevista 2: P7 y P11 |
| RN-02 | El administrador define el máximo de platos por pedido según el flujo del negocio. | Relacionada con Entrevista 1: P12 |
| RN-03 | Solo cocina o el administrador pueden habilitar o deshabilitar un plato, en cualquier momento. | Entrevista 2: P9 |
| RN-04 | Un plato deshabilitado no se puede pedir, pero los pedidos ya confirmados continúan. | Entrevista 2: P9 |
| RN-05 | La hora de recojo debe ser al menos 30 minutos después de crear el pedido. | Entrevista 2: P10; Entrevista 3: P8 |
| RN-07 | El local no se puede cerrar mientras haya pedidos en estado "Pendiente" o "En preparación". | Relacionada con Entrevista 1: P8 y Entrevista 3: P5 |
| RN-08 | El cierre del local es manual. Al cerrarlo, los pedidos en estado "Preparado" pasan a "No recogido". | Relacionada con Entrevista 3: P5 |
| RN-09 | Al abrir el local, los platos deshabilitados siguen así hasta que cocina o el administrador confirme si se habilitan. | Relacionada con Entrevista 2: P9 |
| RN-10 | Un pedido "Recogido" no se puede modificar; con un reembolso total pasa a "Reembolsado" y con uno parcial sigue "Recogido". | Relacionada con Entrevista 1: P14 y Entrevista 3: P7 |
| RN-11 | Solo el administrador puede reembolsar un pedido "Preparado", "Recogido" o "No recogido", cuando el cliente se comunica directamente con él, y debe registrar el motivo y el monto. El pago es simulado: el sistema registra el reembolso, pero la devolución del dinero ocurre fuera de él. | Relacionada con Entrevista 1: P14 y Entrevista 3: P4 |
| RN-13 | No se aceptan pedidos con el local cerrado. | Entrevista 1: P4 |
| RN-14 | No se puede pedir de un plato más porciones que las disponibles en el día. | Relacionada con Entrevista 2: P2 y P8 |
| RN-15 | Las porciones disponibles del día solo se pueden registrar o cambiar con el local cerrado. | Relacionada con Entrevista 1: P7 |
| RN-16 | Al pasar un pedido a "En preparación", si ya hay más de 6 platos en preparación, la cocina ve una advertencia. No se bloquea el cambio. | Entrevista 2: P5 |

## Reglas descartadas

| N.º | Regla | Motivo |
|---|---|---|
| (antigua RN-06) | La cocina puede tener como máximo 6 platos en preparación a la vez, con bloqueo. | La cocinera mencionó 6 platos a la vez (Entrevista 2: P5), pero la cocina lo maneja a mano: de un pedido de 13 platos pueden estar preparados 12 mientras otro pedido de 2 pasa a preparación. Un bloqueo frenaría pedidos grandes. Se conservó como advertencia (RN-16). |
| RN-06 | El total del pedido es la suma de sus platos, sin descuentos. | Es una definición, no una restricción: el total se calcula y nadie puede incumplirlo. Queda documentado en el modelo de datos |
| RN-12 | El pago de un pedido "No recogido" cuenta como ingreso. Solo se reembolsa si el dueño lo autoriza. | El cálculo de ingresos es parte de los reportes, no una restricción. La autorización del dueño no se puede comprobar en el sistema y el reembolso ya lo cubre RN-11 |
| RN-17 | Un pedido "Reembolsado" no cuenta como ingreso. En un reembolso parcial se descuenta el monto reembolsado. | Describe cómo se calcula una métrica de Finanzas, no qué se permite hacer. El cálculo se conserva en el modelo de datos y en las vistas de Finanzas |