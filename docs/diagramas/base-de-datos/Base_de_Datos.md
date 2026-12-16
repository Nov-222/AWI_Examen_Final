# Modelo de datos

![Modelo de datos](Diagrama_Base_De_Datos.png)

El sistema usa **una sola base de datos PostgreSQL**. El código del diagrama está en
[Diagrama_Base_De_Datos.puml](Diagrama_Base_De_Datos.puml).

**PK** es la clave primaria de cada tabla, **FK** una referencia a otra tabla y **UK** un
valor que no se puede repetir.

## Tablas

| Tabla | Qué guarda |
|---|---|
| `usuario` | Clientes y personal |
| `rol` | Los 4 roles |
| `usuario_rol` | Qué roles tiene cada usuario |
| `identidad` | Cuentas de Google y GitHub vinculadas |
| `token_refresco` | Sesiones, para renovar y revocar el token |
| `codigo_oauth` | Códigos de un solo uso del ingreso con Google o GitHub |
| `plato` | Platos, precio y si están habilitados |
| `disponibilidad_diaria` | Porciones por plato y fecha |
| `pedido` | Cliente, estado, horas y modificaciones |
| `detalle_pedido` | Platos, cantidades y precio cobrado |
| `auditoria` | Quién hizo cada acción y cuándo |
| `configuracion` | Estado del local y máximo de platos |

## Relaciones

| Relación | Tipo | Significado |
|---|---|---|
| usuario – usuario_rol | 1 a muchos | Un usuario puede tener varios roles |
| rol – usuario_rol | 1 a muchos | Un rol puede pertenecer a varios usuarios |
| usuario – identidad | 1 a muchos | Un usuario puede entrar con Google y con GitHub |
| usuario – token_refresco | 1 a muchos | Un usuario puede tener varias sesiones |
| usuario – codigo_oauth | 1 a muchos | Cada ingreso con Google o GitHub crea un código temporal |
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

## Tablas de acceso

| Columna | Significado |
|---|---|
| `token_refresco.jti` | Identificador único del token de refresco |
| `token_refresco.expira_en` | Momento en que deja de servir |
| `token_refresco.revocado` | Indica que la sesión ya no es válida, por ejemplo al cerrar sesión |
| `codigo_oauth.codigo_hash` | SHA-256 del código; el código no se guarda en texto |
| `codigo_oauth.expira_en` | Momento en que vence el código |

Solo Django usa estas dos tablas. El usuario de base de datos de Flask no tiene permiso
sobre ellas (`db/init/04-permisos.sh`).

## Restricciones

| Tabla | Restricción |
|---|---|
| `identidad` | `proveedor` es `google` o `github`; el par (`proveedor`, `id_proveedor`) no se repite |
| `plato` | `precio` mayor que 0 |
| `disponibilidad_diaria` | Una fila por plato y fecha; las porciones reservadas no superan las totales |
| `pedido` | `estado` es `pendiente`, `en_preparacion`, `preparado`, `recogido`, `no_recogido` o `reembolsado`; `metodo_pago` es `qr` |
| `detalle_pedido` | `cantidad` y `precio_unitario` mayores que 0 |
| `auditoria` | `accion` es `cambio_estado`, `abrir_local`, `cerrar_local`, `reembolso_total` o `reembolso_parcial`; `monto`, si existe, es mayor que 0 |
| `configuracion` | Una sola fila (`id = 1`); `max_platos_pedido` mayor que 0 |

## Índices

| Columnas | Para qué sirve |
|---|---|
| `usuario_rol (rol_id)` | Buscar usuarios por rol |
| `usuario (apellido_paterno, nombre)` | Ordenar por apellido |
| `identidad (usuario_id)` | Cuentas vinculadas de un usuario |
| `token_refresco (usuario_id)` | Sesiones de un usuario |
| `disponibilidad_diaria (fecha)` | Porciones del día |
| `pedido (cliente_id, creado_en DESC)` | Historial del cliente |
| `pedido (estado)` | Tablero de cocina y cierre del local |
| `pedido (creado_en)` | Historial general y métricas |
| `detalle_pedido (pedido_id)` | Detalle de un pedido |
| `detalle_pedido (plato_id)` | Ventas por plato |
| `auditoria (fecha DESC)` | Consulta de auditoría (HU-20, pendiente) |
| `auditoria (pedido_id)` | Cambios de un pedido |
| `auditoria (usuario_id, fecha DESC)` | Acciones de un usuario |
| `auditoria (accion)` | Filtrar por tipo de acción |

## Reembolsos

El registro de reembolsos desde la aplicación (HU-19) está pendiente; la base ya lo admite.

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