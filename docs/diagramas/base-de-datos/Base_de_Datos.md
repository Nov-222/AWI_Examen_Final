# Modelo de datos

![Modelo de datos](Diagrama_Base_De_Datos.png)

El sistema usa **una sola base de datos PostgreSQL**. El código del diagrama está en
[modelo-datos.puml](Diagrama_Base_De_Datos.puml).

**PK** es la clave primaria de cada tabla, **FK** una referencia a otra tabla y **UK** un
valor que no se puede repetir.

## Relaciones

| Relación | Tipo | Significado |
|---|---|---|
| usuario – usuario_rol | 1 a muchos | Un usuario puede tener varios roles |
| rol – usuario_rol | 1 a muchos | Un rol puede pertenecer a varios usuarios |
| usuario – identidad | 1 a muchos | Un usuario puede entrar con Google y con GitHub |
| usuario – pedido | 1 a muchos | Un cliente hace muchos pedidos; cada pedido es de un solo cliente |
| pedido – detalle_pedido | 1 a muchos | Un pedido tiene al menos una línea de detalle |
| plato – detalle_pedido | 1 a muchos | Un plato aparece en muchos pedidos |
| plato – disponibilidad_diaria | 1 a muchos | Un plato tiene un registro por cada día |
| usuario – auditoria | 1 a muchos | Se sabe quién hizo cada acción |
| pedido – auditoria | 1 a muchos (opcional) | Un pedido puede tener varios registros; un registro puede no tener pedido |

Hay dos relaciones de **muchos a muchos**, resueltas con tablas intermedias:

- **usuario y rol**, mediante `usuario_rol`.
- **pedido y plato**, mediante `detalle_pedido`.

La tabla `configuracion` no se relaciona con otras: tiene una sola fila con el estado del
local y el máximo de platos por pedido.

## Reembolsos

Solo el administrador puede reembolsar, y debe registrar el motivo. El cliente se
comunica directamente con él.

| Caso | Estado del pedido | Registro en `auditoria` |
|---|---|---|
| Reembolso total | Pasa a **Reembolsado** | Usuario, pedido, motivo, monto y fecha |
| Reembolso parcial | Sigue en **Recogido** | Usuario, pedido, motivo, monto y fecha |

Ejemplo de reembolso parcial: un pedido de 3 bolsas del que solo se entregaron 2. Se
devuelve el dinero de los platos faltantes y el pedido sigue como "Recogido".

Los **ingresos** se calculan con el valor de los pedidos pagados. Un pedido "Reembolsado" no
cuenta, y en un reembolso parcial se descuenta el monto reembolsado. Un pedido "No recogido"
sí cuenta, porque el cliente ya lo pagó.

## Decisiones del diseño

- **Sin total en `pedido`:** se calcula a partir de `detalle_pedido`
  (suma de `cantidad × precio_unitario`).
- **`precio_unitario`:** guarda el precio cobrado en ese momento. Si el precio del plato
  cambia, los pedidos anteriores no se alteran.
- **`modificaciones`:** se guarda en `pedido`, como un solo texto. El cliente indica a qué
  plato se refiere.
- **Disponibilidad:** las porciones libres son `porciones_totales - porciones_reservadas`.
  Al reservar solo aumenta `porciones_reservadas`. Hay una sola fila por plato y fecha.
- **Roles:** el cliente no tiene una tabla aparte; es un rol de `usuario`.
- **`identidad`:** guarda las cuentas de Google y GitHub vinculadas, para no duplicar
  usuarios.