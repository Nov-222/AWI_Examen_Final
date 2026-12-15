# Artefacto de desarrollo: sistema de pedidos El Cortijo

## 0. Instrucciones para la IA

Lee solo este archivo y `HISTORIAS.md`. No necesitas más documentos.

- Trabaja **una historia (HU) a la vez**, en el orden de la sección 9.
- Al terminar una HU, **actualiza este archivo**: la sección 8 (reglas), la 9 (trazabilidad) y la 10 (registro de avance). Hazlo antes de pasar a otra, para que otra IA pueda continuar si se acaban los tokens.
- Si algo no está definido aquí, decide lo más simple, anótalo en la sección 10 y no lo inventes como si viniera de una entrevista.
- No agregues funciones, roles ni reglas que no estén en `HISTORIAS.md`.
- Cada HU termina con: rama `feat/hu-XX-nombre`, commits pequeños y un Pull Request con `Closes #N`.

## 1. El proyecto

Aplicación web para recibir y controlar pedidos para recoger de un restaurante pequeño que hoy usa WhatsApp y papel. React + Django + Flask + PostgreSQL, con Docker Compose y Nginx. Se despliega en AWS EC2.

**Decisiones fijas**

- Django opera el negocio y escribe. Flask solo lee y analiza.
- Una sola base PostgreSQL. Flask se conecta con un usuario de solo lectura.
- El pago QR es simulado: al finalizar la compra el pedido queda pagado.
- No existe el estado cancelado. Solo hay reembolsos.
- Fuera de alcance: clientes habituales con pago en efectivo, pago QR real y envíos. Las columnas `es_habitual` y `nit` existen pero no se usan.
- "Ayudante" no es un rol. Quien entrega pedidos usa el rol `cocina`.
- Roles del sistema: `cliente`, `cocina`, `finanzas`, `administrador`. El administrador tiene asignados los otros tres.
- Horas: se guardan en UTC y se muestran en la zona `America/La_Paz`.

**Quién usa qué servidor**

| Servidor | Responsabilidad |
|---|---|
| Django | Autenticación, cliente, cocina, usuarios, menú, configuración y reembolsos |
| Flask | Historial general, última jornada, métricas y consulta de auditoría |

## 2. Convenciones

- **Capas, igual en Django y Flask:** rutas (reciben, validan token y rol, validan el formato), servicios (aplican las reglas y las transacciones) y repositorios (consultan y guardan). Las rutas no tienen reglas ni consultas.
- **Reglas en un solo módulo de Django**, por ejemplo `rules.py`, con una función por regla y los valores en constantes: `MINUTOS_MINIMOS_RECOJO = 30` y `PLATOS_ADVERTENCIA = 6`. El máximo de platos por pedido sale de `configuracion`. Cambiar una regla es cambiar ese módulo, sin tocar rutas ni React. React no copia los valores: los pide a la API.
- **Una prueba automática por regla**, llamada `test_rn_XX`.
- **Estados siempre en minúscula** y con guion bajo en la base de datos y en la API: `pendiente`, `en_preparacion`, `preparado`, `recogido`, `no_recogido`, `reembolsado`. El texto que ve el usuario sí lleva mayúscula inicial y espacios ("En preparación"). Estados del local: `abierto` y `cerrado`.
- **Roles en minúscula** en la base de datos y en el token.
- **Errores en JSON:** `{"code": "RN-05", "description": "texto claro"}`.
- **Códigos HTTP:** 401 sin token válido; 403 sin permiso por rol o por propiedad; 404 si no existe; **422 cuando se viola una regla de negocio o una transición**, con el código de la regla en `code`.
- **Listas:** parámetros `page`, `page_size`, `ordering` y los filtros de cada vista. Respuesta con `results`, `count`, `page` y `page_size`.
- **Estructura sugerida:** `backend_django/`, `backend_flask/`, `frontend/`, `nginx/` y `docker-compose.yml`. Anota en la sección 10 lo que realmente se cree.

## 3. Autenticación y token

Django es el único que **firma** tokens. Flask solo los **verifica**.

- **Algoritmo:** JWT con HS256 (clave compartida).
- **Variables de entorno, iguales en Django y Flask, fuera del repositorio:** `JWT_SECRET_KEY`, `JWT_ISSUER` y `JWT_EXPIRES_MINUTES`.
- **Contenido del token de acceso:**

| Campo | Contenido |
|---|---|
| `sub` | Id del usuario, como texto |
| `username` | Correo o nombre de usuario |
| `roles` | Lista de roles, por ejemplo `["administrador", "cocina"]` |
| `iat`, `exp` | Emisión y vencimiento |
| `iss` | Emisor |

- Los permisos no viajan en el token: cada servidor los deduce de `roles`.
- **Duración:** el token de acceso dura pocos minutos. Un token de refresco dura la jornada y se invalida al cerrar sesión.
- **Verificación:** exigir `exp`, `iat`, `sub` e `iss`, y usar una lista blanca de algoritmos (`algorithms=["HS256"]`), nunca el `alg` que declara el token.
- **Errores:** token ausente, inválido o vencido, 401. Rol sin permiso, 403.
- **Google y GitHub:** Django recibe el código de OAuth, obtiene el correo verificado (en GitHub, con el permiso `user:email`) y busca la identidad. Si no existe pero el correo coincide, la vincula; si no, crea un usuario `cliente`. Luego redirige a React con un **código de un solo uso** que React canjea por el token, para que el token no aparezca en la dirección.
- **Teléfono:** es obligatorio. Tras entrar por primera vez con Google o GitHub se pide en un paso de completar perfil.
- **Cada endpoint** declara qué roles acepta y, si corresponde, comprueba que el recurso sea del usuario.

## 4. Base de datos: qué se ingresa en cada tabla

PostgreSQL. Dinero en `decimal(10,2)`, en bolivianos.

| Tabla | Columnas | Qué se ingresa |
|---|---|---|
| `rol` | id, nombre (único) | Se cargan una vez: `cliente`, `cocina`, `finanzas`, `administrador` |
| `usuario` | id, nombre, apellido_paterno, apellido_materno (nulo), email (único), telefono, nit (nulo), password_hash (nulo), es_habitual, activo | Una fila por persona. `password_hash` queda vacío si solo entra con Google o GitHub. `es_habitual` y `nit` no se usan |
| `usuario_rol` | usuario_id, rol_id | Una fila por cada rol de una persona. Clave primaria compuesta |
| `identidad` | id, usuario_id, proveedor, id_proveedor | Una fila por cuenta de Google o GitHub vinculada. `proveedor` es `google` o `github` |
| `plato` | id, nombre, descripcion, precio, habilitado | Los platos del menú. `habilitado` es verdadero o falso |
| `disponibilidad_diaria` | id, plato_id, fecha, porciones_totales, porciones_reservadas | Una fila por plato y fecha. Cocina fija `porciones_totales`; cada pedido suma a `porciones_reservadas` |
| `pedido` | id, cliente_id, estado, creado_en, hora_recojo, hora_salida (nulo), modificaciones (nulo), metodo_pago, pagado | Un pedido por compra. `estado` inicia en `pendiente`. `metodo_pago` es `qr`. `pagado` es verdadero al confirmar |
| `detalle_pedido` | id, pedido_id, plato_id, cantidad, precio_unitario | Una fila por plato del pedido. `precio_unitario` copia el precio vigente al comprar |
| `auditoria` | id, usuario_id, pedido_id (nulo), accion, motivo (nulo), monto (nulo), fecha | Una fila por cambio de estado, apertura o cierre del local y reembolso. `accion` va en minúscula, por ejemplo `cambio_estado`, `abrir_local`, `cerrar_local`, `reembolso_total` y `reembolso_parcial` |
| `configuracion` | id, local_abierto, max_platos_pedido | Una sola fila. El administrador cambia el máximo; Cocina abre y cierra el local |

- **No hay columna `total`** ni en `pedido` ni en ninguna otra tabla: el total se calcula.
- La carga de datos de prueba (100 000 registros por tabla del dominio) la hace un script reproducible, con datos coherentes entre sí. Las tablas de catálogo (`rol`, `configuracion`, y `plato` y `disponibilidad_diaria` por su tamaño) se justifican por escrito.

## 5. Estados y transiciones

**Pedido**

| Desde | Hacia | Quién | Condición |
|---|---|---|---|
| (nuevo) | `pendiente` | cliente | Local abierto, plato habilitado, porciones, máximo de platos y recojo a 30 minutos o más |
| `pendiente` | `en_preparacion` | cocina | Advertencia si ya hay más de 6 platos en preparación |
| `en_preparacion` | `preparado` | cocina | Ninguna |
| `preparado` | `recogido` | cocina | El cliente recoge |
| `preparado` | `no_recogido` | cocina o administrador | Solo al cerrar el local |
| `preparado`, `recogido`, `no_recogido` | `reembolsado` | administrador | Reembolso total, con motivo y monto |

Un reembolso parcial de un pedido `recogido` no cambia su estado: se registra en `auditoria`.
Toda otra transición responde 422. `reembolsado` es un estado final.

**Plato:** `habilitado` y deshabilitado, cambia cocina o administrador.
**Local:** `cerrado` y `abierto`, cambia cocina o administrador.

## 6. Cálculos

Todo se calcula con consultas de solo lectura. No se guarda ningún total.

- **Total de un pedido:** suma de `cantidad × precio_unitario` de sus `detalle_pedido`.
- **Porciones disponibles de un plato en una fecha:** `porciones_totales - porciones_reservadas`.
- **Reservar porciones:** una sola operación atómica, dentro de la transacción del pedido:

```sql
UPDATE disponibilidad_diaria
SET porciones_reservadas = porciones_reservadas + :cantidad
WHERE plato_id = :plato AND fecha = :fecha
  AND porciones_totales - porciones_reservadas >= :cantidad;
```

Si no actualiza ninguna fila, no alcanza y se rechaza con RN-14.

- **Ingresos de un periodo:** suma del total de los pedidos de ese periodo cuyo estado no es `reembolsado`, menos la suma de `monto` de los reembolsos parciales (`reembolso_parcial` en `auditoria`). Un pedido `no_recogido` sí cuenta.
- **Platos vendidos por plato:** suma de `cantidad` de los pedidos que no son `reembolsado`, agrupada por plato. El más y el menos vendido salen de ese resultado.
- **Jornada:** un día calendario en la zona `America/La_Paz`, según `creado_en`. La última jornada es el día más reciente con pedidos.

## 7. Permisos por rol

| Rol | Puede |
|---|---|
| `cliente` | Ver menú; armar el carrito; finalizar compra; ver solo sus pedidos y su cuenta |
| `cocina` | Ver pedidos y su detalle; cambiar estados; abrir y cerrar el local; habilitar platos; registrar porciones |
| `finanzas` | Historial general y última jornada (solo lectura, en Flask) |
| `administrador` | Todo lo de los otros roles, más usuarios y roles, menú y configuración, métricas, reembolsos y auditoría |

## 8. Reglas de negocio (completar al desarrollar)

Valor de `Dónde se valida`: archivo y función. `Respuesta de la API`: código HTTP y `code`.

| RN | Regla | Dónde se valida | Respuesta de la API | Prueba |
|---|---|---|---|---|
| RN-01 | Un pedido solo admite modificaciones al crearlo | | | |
| RN-02 | El administrador define el máximo de platos por pedido | | | |
| RN-03 | Solo cocina o administrador habilitan o deshabilitan platos | | | |
| RN-04 | Un plato deshabilitado no se puede pedir; lo ya confirmado continúa | | | |
| RN-05 | La hora de recojo es al menos 30 minutos después de crear el pedido | | | |
| RN-07 | No se cierra el local con pedidos `pendiente` o `en_preparacion` | | | |
| RN-08 | Al cerrar el local, los `preparado` pasan a `no_recogido` | | | |
| RN-09 | Al abrir el local, los platos deshabilitados siguen así hasta confirmarlo | | | |
| RN-10 | Un `recogido` no se modifica; reembolso total pasa a `reembolsado`, parcial lo deja `recogido` | | | |
| RN-11 | Solo el administrador reembolsa `preparado`, `recogido` o `no_recogido`, con motivo y monto | | | |
| RN-13 | No se aceptan pedidos con el local cerrado | | | |
| RN-14 | No se piden más porciones que las disponibles del día | | | |
| RN-15 | Las porciones del día solo se cambian con el local cerrado | | | |
| RN-16 | Advertencia si hay más de 6 platos en preparación, sin bloquear | | | |

Reglas descartadas, que no se implementan: RN-06, RN-12 y RN-17.

## 9. Historias y trazabilidad

Orden sugerido de desarrollo: base de datos y Docker, HU-01 a HU-03, HU-16, HU-17, HU-11, HU-12, HU-10, HU-04 a HU-06, HU-08, HU-09, HU-07, HU-19, HU-13, HU-14, HU-18, HU-20, HU-15, y el despliegue.

Completa `Issue`, `Endpoint` y `Prueba` al terminar cada HU. Es la tabla de trazabilidad del informe.

| HU | Entrevista de origen | Regla o rol | Issue | Endpoint | Prueba |
|---|---|---|---|---|---|
| HU-01 | Relacionada con E1: P11; E3: P2 | todos | | | |
| HU-02 | Relacionada con E1: P2 y P11; E3: P2 y P10 | cliente | | | |
| HU-03 | Relacionada con E3: P2 y P10 | todos | | | |
| HU-04 | E1: P2, P4 y P11; E2: P6 y P9 | cliente, RN-04, RN-13 | | | |
| HU-05 | E1: P2; E2: P7; E3: P8 | cliente, RN-01, RN-05 | | | |
| HU-06 | E1: P4, P5, P8 y P9; E2: P2, P8 y P10; E3: P8 y P9 | cliente, RN-02, 04, 05, 13, 14 | | | |
| HU-07 | Relacionada con E1: P11; E3: P2 | cliente | | | |
| HU-08 | E1: P3; E2: P1 y P3; E3: P1 y P2 | cocina | | | |
| HU-09 | E2: P1, P3 y P5; E3: P1 y P2 | cocina, RN-01, 10, 16 | | | |
| HU-10 | E1: P4 y P8; E3: P5 | cocina, RN-07, 08, 09, 13 | | | |
| HU-11 | E2: P6 y P9 | cocina, RN-03, RN-04 | | | |
| HU-12 | Relacionada con E1: P7; E2: P2, P6 y P8 | cocina, RN-14, RN-15 | | | |
| HU-13 | Relacionada con E1: P8 y P13 | finanzas | | | |
| HU-14 | E1: P8 y P13 | finanzas | | | |
| HU-15 | Relacionada con E1: P2, P8 y P9 | administrador | | | |
| HU-16 | Relacionada con E1: P9 | administrador | | | |
| HU-17 | E1: P9; relacionada con P12 | administrador, RN-02 | | | |
| HU-18 | E1: P13 | administrador | | | |
| HU-19 | E1: P6 y P14; E3: P4 y P7 | administrador, RN-10, RN-11 | | | |
| HU-20 | E1: P14; E3: P4 y P7 | administrador | | | |

## 10. Registro de avance

Agrega una entrada por HU terminada, la más reciente al final. Anota solo archivos y funciones reales.

Plantilla:

```
### HU-XX: título
- Estado: terminada
- Rama y PR: feat/hu-xx-nombre, #N
- Archivos creados o cambiados:
  - ruta/archivo.py: qué contiene
- Funciones y endpoints:
  - nombre_funcion(): qué hace
  - METODO /ruta: roles, entrada, salida, códigos
- Pruebas: archivo y nombres de las pruebas
- Decisiones o supuestos:
```

### Avance actual

- Documentación terminada: reglas, historias, diagramas y decisiones.
- Código: sin empezar.

## 11. Al terminar cada HU

- [ ] Las pruebas de sus reglas pasan.
- [ ] Probado como cada rol que interviene: el que debe, y uno que no debe (403).
- [ ] Sección 8 completada para las reglas de la HU.
- [ ] Fila de la HU completada en la sección 9.
- [ ] Entrada agregada en la sección 10.
- [ ] Commit con un mensaje claro y Pull Request con `Closes #N`.