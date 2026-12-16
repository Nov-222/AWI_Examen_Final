# Sistema de pedidos para un restaurante

Aplicación web para recibir, preparar y controlar pedidos para recoger, pensada para un
equipo pequeño que hoy trabaja con WhatsApp y papel.

## Contenido

1. [Introducción](#1-introducción)
2. [Problema](#2-problema)
3. [Solución propuesta](#3-solución-propuesta)
4. [Acceso al sistema](#4-acceso-al-sistema)
5. [Roles y vistas](#5-roles-y-vistas)
6. [Comportamiento común](#6-comportamiento-común)
7. [Alcance](#7-alcance)
8. [Tecnologías](#8-tecnologías)
9. [Arquitectura](#9-arquitectura)
10. [Cumplimiento de requisitos](#10-cumplimiento-de-requisitos)
11. [Cómo ejecutarlo](#11-cómo-ejecutarlo)
12. [Despliegue planteado (no aplicado)](#12-despliegue-planteado-no-aplicado)
13. [Limitaciones conocidas](#13-limitaciones-conocidas)
14. [Documentación](#14-documentación)
15. [Estado de implementación y trazabilidad por historias de usuario](#15-estado-de-implementación-y-trazabilidad-por-historias-de-usuario)
16. [Informe de lo que salió mal](#16-informe-de-lo-que-salió-mal)

## 1. Introducción

Este proyecto es una aplicación web para gestionar los pedidos de un restaurante
pequeño. Al tratarse de un equipo reducido, cada integrante cumple varias funciones:
recibir pedidos, cocinar, comprar insumos, entregar, cobrar y registrar las ganancias.

Los requisitos se obtuvieron de tres entrevistas realizadas el 2026-12-13 a la
administradora, la cocinera y el ayudante del negocio. Las personas, las preguntas, las
respuestas y las evidencias firmadas están en `docs/entrevistas/`.

En esta entrega se desarrollaron y validaron a plenitud las historias de usuario **HU-00** (base de datos, carga de volumen y entorno Docker), **HU-01 a HU-13** (acceso, registro, cierre de sesión, flujo completo de cliente, operación integral de cocina y consulta de historial general en finanzas) y **HU-18** (métricas de negocio para administración).

## 2. Problema

Los clientes ven el menú en los estados y grupos de WhatsApp, y envían sus pedidos por el
mismo medio. Luego el pedido se anota en un ticket y la cocina usa fichas de colores para
representar cada plato. Esta forma de trabajo genera varias dificultades:

- Es necesario revisar cada conversación para atender los pedidos.
- A veces se olvidan las modificaciones que pide el cliente.
- Algunos clientes no se enteran a tiempo de que un plato se acabó.
- Las ventas y los ingresos se calculan a mano.

## 3. Solución propuesta

Una aplicación donde el cliente hace su pedido, la cocina lo atiende y el negocio controla
sus ventas. El objetivo es reducir la carga de atención por WhatsApp y disminuir los
errores en la gestión de pedidos.

```mermaid
flowchart LR
    A[Cliente finaliza<br>la compra] --> B[Pendiente]
    B --> C[En preparación]
    C --> D[Preparado]
    D --> E[Recogido]
    D --> F[No recogido]
```

El administrador puede reembolsar un pedido en los casos indicados en las
[máquinas de estados](docs/diagramas/maquina-estados/Maquina_de_Estados.md).

## 4. Acceso al sistema

Existe una sola pantalla de inicio de sesión. Se puede ingresar con usuario y contraseña,
Google o GitHub, y el sistema muestra las vistas que corresponden al rol.

Solo los clientes pueden crear su propia cuenta. Si ingresan con Google o GitHub, completan
su perfil con el teléfono antes de usar el sistema. Las cuentas de Cocina, Finanzas y
Administrador las crea el administrador.

En el flujo técnico implementado:

- El registro autónomo crea usuarios exclusivamente con el rol `cliente` y exige nombre, apellido paterno, correo único (insensible a mayúsculas) y teléfono de 8 dígitos iniciado en 6 o 7.
- Quien ingresa por primera vez mediante Google o GitHub y carece de teléfono o apellido paterno es redirigido a completar su perfil (`PATCH /api/cuenta/perfil`) antes de poder operar sobre el menú o realizar pedidos.
- El acceso genera un token JWT de corta duración (almacenado en memoria en el navegador) y un token de refresco persistido en `token_refresco` (almacenado en `sessionStorage` en el cliente), el cual se revoca explícitamente al cerrar sesión (`POST /api/auth/logout`).

## 5. Roles y vistas

Los roles del sistema describen funciones, no cargos. En un restaurante pequeño una misma
persona cumple varias, y "ayudante" no es un rol: quien apoya lleva el ticket a la cocina o
entrega los pedidos, y eso lo hace el rol Cocina.

| Rol | Qué puede hacer | Entrevista de origen | Quién lo ejerce hoy |
|---|---|---|---|
| Cliente | Ver el menú, armar su carrito, indicar modificaciones y hora de recojo, finalizar la compra y ver su historial. Con el local cerrado solo ve los platos | Entrevista 1: P2, P4 y P11; Entrevista 2: P7; Entrevista 3: P8 | Los clientes, hoy por WhatsApp |
| Cocina | Ver los pedidos y su detalle, cambiar su estado hasta entregarlos, abrir y cerrar el local, habilitar y deshabilitar platos y registrar las porciones del día | Entrevista 2: P1, P3 y P9; Entrevista 1: P4; Entrevista 3: P1 y P2 | Verónica, y Aaron cuando lleva tickets o entrega |
| Finanzas | Consultar el historial de pedidos con filtros por fecha y la última jornada, con sus ganancias y platos más vendidos | Relacionada con Entrevista 1: P8 y P13 | Nancy |
| Administrador | Gestionar usuarios y roles, el menú, los precios y el máximo de platos por pedido; ver métricas y auditoría; registrar reembolsos. Además tiene asignados los otros tres roles | Entrevista 1: P9, P13 y P14; relacionada con P12; Entrevista 3: P4 y P7 | Nancy |

**Roles deducidos.** La separación de Finanzas es una deducción: nadie del negocio la ejerce
de forma exclusiva, pero permite que una persona vea las cuentas sin cambiar pedidos. Que el
administrador tenga asignados los otros tres roles responde a que, en el negocio, Nancy
cumple varias funciones a la vez. Cada rol conserva sus propias vistas y sus permisos en los
servidores; el administrador cambia de rol con una barra adicional.

Cada rol navega entre sus vistas con una barra superior, que incluye la opción de ver la
cuenta y cerrar sesión.

### 5.1 Cliente

| Vista | Funciones | Origen |
|---|---|---|
| Menú | Ver los platos, agregarlos al carrito o quitarlos | Entrevista 1: P2 y P11 |
| Carrito | Revisar los platos, escribir modificaciones, elegir la hora de recojo, ver el total y finalizar la compra | Entrevista 2: P7; Entrevista 3: P8 |
| Historial de compras | Ver sus propios pedidos y el estado de cada uno | Relacionada con Entrevista 1: P11 |
| Mi cuenta | Ver sus datos y cerrar sesión | Relacionada con Entrevista 3: P2 |

El pago por QR (Entrevista 1: P5) es simulado: al finalizar la compra, el pedido queda
registrado como pagado y el cliente pasa al historial, donde aparece como "Pendiente".

Cuando el local está cerrado, el cliente solo puede ver los platos (Entrevista 1: P4).

### 5.2 Cocina

| Vista | Funciones | Origen |
|---|---|---|
| Pedidos | Ver los pedidos en cuatro columnas: Pendiente, En preparación, Preparado y Finalizados (Recogido y No recogido). Cambiar su estado | Entrevista 2: P1 y P3 |
| Local y platos | Abrir y cerrar el local; habilitar y deshabilitar platos | Entrevista 1: P4; Entrevista 2: P9 |
| Disponibilidad | Registrar las porciones de cada plato para el día, solo con el local cerrado | Entrevista 2: P2; relacionada con Entrevista 1: P7 |

Al seleccionar un pedido se muestra su detalle: cliente, teléfono, platos, modificaciones,
total y estado.

### 5.3 Finanzas

| Vista | Funciones | Origen |
|---|---|---|
| Historial general | Ver todos los pedidos y filtrarlos por fecha o rango de fechas | Entrevista 1: P13 |
| Última jornada | Ver los pedidos, la ganancia total y los platos más vendidos de la última apertura | Entrevista 1: P8 y P13 |

La vista **Última jornada** muestra los platos más vendidos en un gráfico de torta y, al
lado, una leyenda con el color y la cantidad de cada plato. Cuando el local está cerrado,
permite elegir una fecha anterior, por ejemplo un viernes o un sábado, para ver esa
jornada.

### 5.4 Administrador

El administrador tiene además asignados los roles de Cliente, Cocina y Finanzas. Una
segunda barra le permite cambiar de rol, y dentro de cada uno usa la barra de ese rol.

Sus vistas propias son:

| Vista | Funciones | Origen |
|---|---|---|
| Usuarios y roles | Crear cuentas de Cocina y Finanzas, asignar roles y deshabilitar usuarios | Relacionada con Entrevista 1: P9 |
| Menú y configuración | Crear y editar platos, cambiar precios y definir el máximo de platos por pedido | Entrevista 1: P9; relacionada con P12 |
| Métricas | Ver ingresos, cantidad de platos vendidos, y el más y el menos vendido | Entrevista 1: P13 |
| Auditoría | Ver quién hizo cada cambio, cuándo y por qué; registrar reembolsos totales o parciales | Entrevista 1: P14; Entrevista 3: P4 y P7 |

## 6. Comportamiento común

- Las listas se paginan, filtran y ordenan en el servidor.
- Toda vista indica si está cargando, si no hay resultados o si ocurrió un error, y
  permite reintentar.
- Los cambios se reflejan en las demás vistas sin recargar la página.
- Los formularios muestran los errores antes de enviar y conservan lo escrito.
- El sistema se puede usar desde el celular y solo con el teclado.
- Al cerrar sesión no queda visible información del usuario anterior.
- Cada servidor valida el rol en cada operación; ocultar un botón no es suficiente.

Cómo se logra cada punto está en la [sección 10](#10-cumplimiento-de-requisitos), requisito 10.

## 7. Alcance

El sistema se centra en pedidos para recoger. El envío por Yango es un servicio aparte,
que el cliente paga directamente.

En el alcance implementado en esta etapa se encuentran operativas de extremo a extremo las historias **HU-00**, **HU-01 a HU-13** y **HU-18**, cubriendo autenticación, registro y perfil, gestión de sesión, catálogo y carrito, compra atómica, historial del cliente, tablero y operación completa de cocina (pedidos, cambio de estados, apertura/cierre de local, habilitación de platos y porciones diarias), historial general en Finanzas y métricas en Administración.

### Mejoras a futuro

- Identificar a los clientes habituales y permitirles pagar en efectivo.
- Integrar un pago QR real.
- Firma asimétrica del token (RS256), para que solo Django pueda firmar.
- Completar las historias restantes del backlog del proyecto (**HU-14** última jornada, **HU-15** cambio de rol en barra administrativa, **HU-16** gestión de usuarios y roles, **HU-17** gestión de menú y configuración, **HU-19** registro de reembolsos y **HU-20** consulta de auditoría).

## 8. Tecnologías

| Parte | Tecnología |
|---|---|
| Interfaz | React |
| Servidores | Django y Flask |
| Base de datos | PostgreSQL |
| Ejecución | Docker Compose |
| Entrada y HTTPS | Nginx; HTTPS con Let's Encrypt (planteado, no aplicado) |
| Despliegue | AWS EC2 (planteado, no aplicado) |

### Reparto entre Django y Flask

Django ejecuta el negocio y Flask lo analiza.

| Vista o función | Servidor |
|---|---|
| Inicio de sesión, registro y emisión del token | Django |
| Cliente: menú, carrito, historial de compras y cuenta | Django |
| Cocina: pedidos, local, platos y disponibilidad | Django |
| Administrador: usuarios, menú y configuración | Django |
| Administrador: registro de reembolsos | Django |
| Finanzas: historial general y última jornada | Flask |
| Administrador: métricas y consulta de auditoría | Flask |

- **Django** modifica los datos y aplica las reglas de negocio, cada una en un solo lugar.
- **Flask** solo lee: filtra, agrupa y calcula ingresos y platos más vendidos.
- Ambos usan la misma base de datos y el mismo token. Django lo emite; Flask lo verifica y
  comprueba el rol.

Las alternativas descartadas están en la
[decisión del reparto](docs/decisiones/Decision_Django_Flask.md).

## 9. Arquitectura

![Diagrama de componentes](docs/diagramas/diagramas-componentes/Diagrama_De_Componentes.png)

El sistema tiene una interfaz en React, dos servidores y una sola base de datos. Django y
Flask se organizan en las mismas tres capas:

| Capa | Responsabilidad |
|---|---|
| Rutas | Reciben la petición, verifican token y rol, validan el formato y responden |
| Servicios | Aplican las reglas, comprueban a quién pertenece cada recurso y manejan las transacciones |
| Repositorios | Consultan y guardan los datos, con paginación, filtros y orden |

- Django lee y escribe en la base de datos; Flask usa un usuario de solo lectura.
- Las reglas de negocio están en un módulo de Django (`backend_django/api/reglas.py`), con
  pruebas automáticas.
- Docker Compose levanta el frontend (React servido por Nginx, que envía `/api/finanzas/` a Flask
  y el resto de `/api/` a Django), Django, Flask y PostgreSQL con un solo comando, y otro comando
  carga los datos (ver [sección 11](#11-cómo-ejecutarlo)). Como el navegador usa un solo origen,
  en local no se necesita CORS.

El detalle está en el [diagrama de componentes](docs/diagramas/diagramas-componentes/Diagrama_De_Componentes.md).

### Comunicación entre las partes

| Desde | Hacia | Forma |
|---|---|---|
| React | Django y Flask | HTTP con JSON y token (HTTPS en el despliegue planteado) |
| Django | Google y GitHub | OAuth |
| Django | PostgreSQL | Lectura y escritura |
| Flask | PostgreSQL | Solo lectura |

### Contrato de la API

Todos los endpoints cuelgan de `/api`, en el mismo origen que React, y reciben y devuelven JSON.
Las rutas con rol exigen `Authorization: Bearer <access_token>`. Los errores tienen la forma
`{"code": "...", "description": "..."}`. El detalle completo, con ejemplos, está en el
[contrato de la API](docs/api/Contrato_API.md).

**Códigos comunes**, que no se repiten en las tablas: 400 `VAL-01` (el cuerpo no es un JSON
válido), 401 `AUTH-05` (sin sesión o vencida), 403 `AUTH-06` (rol sin permiso) y 405 `HTTP-405`
(método no permitido).

En las tablas, `sesión` es `{access_token, token_type, expires_in, refresh_token, usuario}`;
`lista` es `{results, count, page, page_size}`; y `?` marca un dato opcional.

#### Acceso y cuenta (Django)

| Endpoint | Acceso | Entrada | Salida correcta | Errores propios |
|---|---|---|---|---|
| `POST /api/auth/login` | Público | `email`, `password` | 200 sesión | 400 `VAL-02`; 401 `AUTH-01` |
| `POST /api/auth/refresh` | Token de refresco | `refresh_token` | 200 sesión sin `refresh_token` | 400 `VAL-02`; 401 `AUTH-02` |
| `POST /api/auth/canjear-codigo` | Código de un solo uso | `codigo` | 200 sesión | 400 `VAL-02`; 401 `AUTH-03` |
| `GET /api/auth/oauth/<proveedor>/login` | Público | `google` o `github` | 302 al proveedor | 404 `HTTP-404` |
| `GET /api/auth/oauth/<proveedor>/callback` | Proveedor | `code`, `state` | 302 a React con `codigo` | 302 con `error=AUTH-04` o `AUTH-01`; 404 `HTTP-404` |
| `POST /api/auth/registro` | Público | `nombre`, `apellido_paterno`, `apellido_materno?`, `email`, `telefono`, `nit?`, `password` | 201 sesión | 400 `VAL-02`; 409 `REG-01` |
| `PATCH /api/cuenta/perfil` | cliente | `telefono`, `apellido_paterno?` | 200 `{usuario}` | 400 `VAL-02` |
| `GET /api/cuenta` | Cualquier rol | Ninguna | 200 `{usuario}` | Solo los comunes |
| `POST /api/auth/logout` | Token de refresco | `refresh_token` | 200 `{}` | 400 `VAL-02`; 401 `AUTH-02` |

#### Cliente (Django)

Exigen rol `cliente` y perfil completo (403 `PERFIL-01`).

| Endpoint | Entrada | Salida correcta | Errores propios |
|---|---|---|---|
| `GET /api/menu` | `nombre?`, `ordering?`, `page?`, `page_size?` | 200 lista de platos con `local_abierto`, `fecha`, `max_platos_pedido`, `hora_minima_recojo` | 400 `VAL-02` |
| `POST /api/pedidos` | `platos [{plato_id, cantidad}]`, `modificaciones?`, `hora_recojo` | 201 `{id, estado, pagado, hora_recojo, modificaciones, total, platos}` | 400 `VAL-02`; 404 `PED-01`; 422 `RN-13`, `RN-04`, `RN-02`, `RN-05`, `RN-14` |
| `GET /api/mis-pedidos` | `estado?`, `ordering?`, `page?`, `page_size?` | 200 lista de pedidos | 400 `VAL-02` |
| `GET /api/mis-pedidos/<id>` | Id del pedido | 200 pedido con sus platos | 403 `PED-02`; 404 `PED-03` |

#### Cocina (Django)

| Endpoint | Rol | Entrada | Salida correcta | Errores propios |
|---|---|---|---|---|
| `GET /api/cocina/pedidos` | cocina | Ninguna | 200 `{fecha, local_abierto, columnas}` | Solo los comunes |
| `GET /api/cocina/pedidos/<id>` | cocina | Id del pedido | 200 detalle con `cliente` y `platos` | 404 `PED-03` |
| `PATCH /api/cocina/pedidos/<id>/estado` | cocina | `estado` | 200 `{id, estado, advertencia}` | 400 `VAL-02`; 404 `PED-03`; 422 `RN-01`, `RN-10`, `PED-04` |
| `GET /api/cocina/local` | cocina | Ninguna | 200 `{local_abierto, platos_deshabilitados, sin_terminar, preparados}` | Solo los comunes |
| `POST /api/cocina/local/abrir` | cocina | `habilitar?` (ids de platos) | 200 `{local_abierto, habilitados}` | 400 `VAL-02`; 422 `LOC-01` |
| `POST /api/cocina/local/cerrar` | cocina | Ninguna | 200 `{local_abierto, no_recogidos}` | 422 `LOC-02`, `RN-07` |
| `GET /api/cocina/platos` | cocina, administrador | `nombre?`, `habilitado?`, `page?`, `page_size?` | 200 lista de platos | 400 `VAL-02` |
| `PATCH /api/cocina/platos/<id>` | cocina, administrador | `habilitado` | 200 plato | 400 `VAL-02`; 404 `PLATO-01` |
| `GET /api/cocina/porciones` | cocina, administrador | `nombre?`, `page?`, `page_size?` | 200 lista con `fecha` y `local_abierto` | 400 `VAL-02` |
| `PATCH /api/cocina/porciones/<plato_id>` | cocina, administrador | `porciones_totales` | 200 porciones del plato | 400 `VAL-02`; 404 `PLATO-01`; 422 `RN-15`, `POR-01` |

#### Finanzas y métricas (Flask)

| Endpoint | Rol | Entrada | Salida correcta | Errores propios |
|---|---|---|---|---|
| `GET /api/finanzas/pedidos` | finanzas, administrador | `fecha?` o `desde?` y `hasta?`; `estado?`, `ordering?`, `page?`, `page_size?` | 200 lista de `{id, creado_en, cliente, estado, total}` | 400 `VAL-02`; 500 `HTTP-500` |
| `GET /api/finanzas/metricas` | administrador | `fecha?` o `desde?` y `hasta?` | 200 `{ingresos, total_platos_vendidos, plato_mas_vendido, plato_menos_vendido, platos}` | 400 `VAL-02`; 500 `HTTP-500` |

En Django, una ruta inexistente o un error inesperado responden con la página estándar de Django
y no con el formato JSON.

### Autenticación

![Flujo de autenticación](docs/diagramas/flujo-autenticacion/Diagrama_De_Autenticacion.png)

Se puede ingresar con usuario y contraseña, Google o GitHub. En los tres casos Django
emite el mismo tipo de token (JWT firmado con HS256, de corta duración), que Django y Flask
verifican junto con el rol en cada petición. Token ausente o inválido: 401; rol sin
permiso: 403. Con Google y GitHub, React canjea un código de un solo uso por el token, para
que no aparezca en la dirección del navegador.

El detalle está en el
[flujo de autenticación](docs/diagramas/flujo-autenticacion/Diagrama_De_Autenticacion.md) y
en la [decisión de autenticación](docs/decisiones/Decision_Autenticacion.md).

### Base de datos y datos de prueba

![Modelo de datos](docs/diagramas/base-de-datos/Diagrama_Base_De_Datos.png)

El sistema usa una sola base de datos PostgreSQL con 12 tablas:

| Grupo | Tablas | Para qué |
|---|---|---|
| Cuentas | `usuario`, `rol`, `usuario_rol` | Personas y sus roles |
| Acceso | `identidad`, `token_refresco`, `codigo_oauth` | Google, GitHub y sesiones |
| Menú | `plato`, `disponibilidad_diaria` | Platos y porciones por día |
| Pedidos | `pedido`, `detalle_pedido` | Compras y sus platos |
| Control | `auditoria`, `configuracion` | Registro de acciones y estado del local |

**Creación y permisos.** La base se crea con los scripts de `db/init/` (`01-roles.sh`,
`02-schema.sql`, `03-catalogo.sql` y `04-permisos.sh`). Los modelos de Django declaran
`managed = False`, así que el esquema SQL es la única fuente de verdad. Hay dos usuarios de
conexión: el de Django lee y escribe; el de Flask solo lee y no tiene acceso a
`token_refresco` ni a `codigo_oauth`. Por eso Flask no puede modificar pedidos, precios ni
auditoría.

**Integridad.** Las claves foráneas, los valores únicos y las restricciones `CHECK` impiden,
por ejemplo, reservar más porciones que las disponibles o guardar un estado de pedido que no
existe. El total de un pedido no se almacena: se calcula como
`SUM(cantidad × precio_unitario)`, y los ingresos descuentan los reembolsos.

**Datos de volumen.** Los 4 roles, los 8 platos y la configuración inicial se cargan al crear
la base. El script `db/seed/seed.py` (semilla fija 42) genera 3 años de operación simulada
(2023-12-16 a 2026-12-14) y al final verifica que los datos sean coherentes:

| Tabla | Filas | Tipo |
|---|---|---|
| `usuario` | 100 004 | Dominio (100 000 clientes y 4 cuentas de personal) |
| `usuario_rol` | 100 007 | Dominio |
| `pedido` | 100 000 | Dominio |
| `detalle_pedido` | 165 125 | Dominio |
| `auditoria` | 307 911 | Dominio |
| `identidad` | 29 871 | Solo clientes con Google o GitHub (30 % simulado) |
| `disponibilidad_diaria` | 8 760 | Calendario: 8 platos × 1 095 días |
| `rol`, `plato`, `configuracion` | 4, 8 y 1 | Catálogos fijos |
| `token_refresco`, `codigo_oauth` | 0 al cargar | Temporales: se llenan al usar el sistema |

`identidad` y `disponibilidad_diaria` no llegan a 100 000 filas. La primera depende de
cuántos clientes usan Google o GitHub, y la segunda de los platos y los días de operación.

Más detalle en [Base de datos](docs/diagramas/base-de-datos/Base_de_Datos.md) y en
[Decisión: generación de datos](docs/decisiones/Decision_Generacion_De_Datos.md).

## 10. Cumplimiento de requisitos

Estado de cada requisito al momento de esta entrega:

| # | Estado | Qué falta |
|---|---|---|
| 1 | Cumplido | Probar Google y GitHub en el navegador (las pruebas automáticas simulan a los proveedores) |
| 2 | Cumplido | Nada |
| 3 | Parcial | Vistas de Finanzas (falta Última jornada) y de Administración (faltan 4 de 5) |
| 4 | Cumplido | 13 de 14 reglas implementadas; RN-11 llega con HU-19 |
| 5 | Cumplido, con dos tablas por justificar | `identidad` (unas 30 000) y `disponibilidad_diaria` (8 760) no llegan a 100 000 |
| 6 | Cumplido | Medir los tiempos con 100 000 registros |
| 7 | Parcial | 1 de 3 vistas (Métricas); faltan usuarios y roles y auditoría |
| 8 | Cumplido | Nada |
| 9 | Cumplido | Nada |
| 10 | Parcial | Comprobar celular y solo teclado en cada vista; medir el rendimiento tras cientos de navegaciones |
| 11 | No cumplido | Todo el despliegue |

| # | Requisito | Cómo se cumple | Dónde está | Prueba |
|---|---|---|---|---|
| 1 | Autenticación única | Django emite un JWT con los tres métodos; Flask lo verifica | `backend_django/api/comun/tokens.py`, `backend_flask/api/comun/tokens.py` | `test_login`, `test_oauth`, `test_tokens`, `test_sesion`, `test_refresco` |
| 2 | Autorización en ambos servidores | Cada ruta valida rol mediante decoradores (`@requiere_sesion`) y, cuando corresponde, propiedad del recurso; Flask refuerza además solo lectura en ruta, conexión y permisos SQL | `backend_django/api/comun/autenticacion.py`, `backend_flask/api/comun/autenticacion.py`, `historial_servicio.py` | `test_registro`, `test_perfil`, `test_historial` (Django y Flask), `test_cocina`, `test_plato`, `test_porcion`, `test_metricas` |
| 3 | 4 roles con permisos distintos | Cliente, Cocina, Finanzas y Administrador; vistas filtradas por rol en frontend y bloqueadas en rutas y backends | `frontend/src/configuracion/vistasPorRol.js`, `frontend/src/rutas/RutaProtegida.jsx`, `backend_django/api/comun/autenticacion.py` | `test_plato`, `test_porcion`, `test_cocina`, `test_historial`, `test_metricas` |
| 4 | Más de 10 reglas | 13 reglas activas implementadas y centralizadas en un módulo único de Django (`RN-01` a `RN-05`, `RN-07` a `RN-10`, `RN-13` a `RN-16`; reglas `RN-06`, `RN-12` y `RN-17` descartadas, `RN-11` vinculada a HU-19) | `backend_django/api/reglas.py`; en [REGLAS.md](REGLAS.md) se detalla, por regla, cómo se valida, qué responde la API y su prueba | `test_menu`, `test_carrito`, `test_pedido`, `test_local`, `test_plato`, `test_porcion`, `test_estado` |
| 5 | Datos en volumen | Script reproducible con semilla fija y verificaciones de coherencia | `db/seed/seed.py` | Verificación al final del script |
| 6 | Listas en el servidor | Paginación (`page`, `page_size`), filtros y ordenamiento (`ordering`) en la capa de repositorios | `backend_django/api/repositorios/`, `backend_flask/api/repositorios/` | `test_menu`, `test_historial` (Django y Flask), `test_plato`, `test_porcion` |
| 7 | Panel de administración propio | **Parcial: 1 de 3 vistas.** Vista de Métricas implementada a medida en React con consumo de Flask (`/metricas`), independiente del admin por defecto de Django. Faltan usuarios y roles (HU-16) y auditoría (HU-20) | `frontend/src/paginas/metricas/Metricas.jsx`, `frontend/src/rutas/modulos/metricasRutas.jsx` | `backend_flask/tests/test_metricas.py` |
| 8 | Arquitectura por capas | Rutas, servicios y repositorios en Django y Flask, y flujo página -> servicio -> repositorio en React | `backend_django/api/`, `backend_flask/api/`, `frontend/src/` | No aplica |
| 9 | PostgreSQL y Docker Compose | Un comando levanta todo y otro carga los datos | `docker-compose.yml`, `db/` | Ver sección 11 |
| 10 | Jornada de trabajo completa | Ver tabla siguiente | `frontend/src/` | Verificación funcional de interfaz y compilación (`npm run build`) |
| 11 | Todo desplegado | **No cumplido.** Solo está planteado: AWS EC2, Nginx, HTTPS y cuatro subdominios | [Diagrama de despliegue](docs/diagramas/despliegue/Diagrama_De_Despliegue.md) | Sin verificar (ver sección 12) |

### Requisito 10: jornada de trabajo completa

| Comportamiento | Técnica usada | Dónde |
|---|---|---|
| Estados de carga, vacío y error, con reintentar | Renderizado condicional explícito de estados de carga, vacío y error con acción de reintento y visualización de disponibilidad del local sin parpadeos previos | `frontend/src/componentes/Aviso.jsx`, `frontend/src/componentes/EstadoLocal.jsx` y páginas de módulos (`Menu.jsx`, `MisPedidos.jsx`, `PedidosCocina.jsx`, `HistorialGeneral.jsx`, `Metricas.jsx`) |
| Rendimiento estable tras cientos de navegaciones | Consultas periódicas con `setTimeout` que se cancelan al salir de la vista, paginación acotada en servidor y límite de pedidos por columna del tablero de cocina (`LIMITE_ACTIVOS`, `LIMITE_FINALIZADOS`) | `frontend/src/paginas/menu/Menu.jsx`, `frontend/src/paginas/historial/MisPedidos.jsx`, `frontend/src/paginas/cocina/PedidosCocina.jsx`, `backend_django/api/servicios/cocina_servicio.py` |
| Mostrar solo el resultado del último filtro | Cada vista que consulta datos marca su consulta como vigente (variable `vigente`) y descarta la respuesta si el filtro cambió o la vista se cerró: solo se muestra el resultado de la última consulta | `Menu.jsx`, `MisPedidos.jsx`, `PedidosCocina.jsx`, `DetallePedido.jsx`, `Platos.jsx`, `Porciones.jsx`, `Local.jsx`, `Carrito.jsx`, `HistorialGeneral.jsx` y `Metricas.jsx` |
| Cambios visibles en otras vistas sin recargar | Sondeo periódico cada 5 segundos en vistas operativas (menú, historial de cliente, tablero y detalle de cocina, platos y porciones) y recarga inmediata tras mutaciones | `Menu.jsx`, `MisPedidos.jsx`, `PedidosCocina.jsx`, `DetallePedido.jsx`, `Platos.jsx`, `Porciones.jsx` |
| Sin rastro del usuario anterior al cerrar sesión | Revocación del `refresh_token` en servidor, limpieza de `sessionStorage` (tokens y carrito por usuario) y recarga limpia hacia `/ingreso` descartando estado y caché en memoria | `frontend/src/contextos/SesionContexto.jsx`, `frontend/src/servicios/loginServicio.js`, `frontend/src/contextos/useCarrito.js` |
| Validar antes de enviar y conservar lo escrito | Validaciones síncronas en cliente antes de invocar la API y preservación del estado de formulario y carrito ante respuestas de error 400/409/422 del servidor | `frontend/src/utilidades/validaciones.js`, `frontend/src/utilidades/validacionesCuenta.js`, `frontend/src/componentes/Campo.jsx`, `frontend/src/paginas/carrito/Carrito.jsx` |
| Uso desde el celular y con teclado | CSS modular por componente y por página, desplazamiento horizontal en el tablero de cocina y cierre del detalle con la tecla `Escape`. Pendiente de comprobar: recorrer cada vista en una ventana angosta y solo con Tab y Enter | `frontend/src/estilos/`, `frontend/src/componentes/`, `frontend/src/paginas/cocina/DetallePedido.jsx` |

## 11. Cómo ejecutarlo

```bash
cp .env.example .env              # y cambiar las claves
docker compose up -d --build      # levanta el frontend (React con Nginx), Django, Flask y PostgreSQL
docker compose run --rm seed      # carga el volumen de datos (unos 20 segundos)
```

Django espera a que termine el servicio `seed`, así que `docker compose up` ya carga los datos en el primer
arranque; el segundo comando sirve para repetir la carga y no hace nada si la base ya tiene datos. La base queda
publicada en el puerto 5433 de la máquina local, solo para desarrollo.

Para empezar de cero: `docker compose down -v`. Sin `-v` los datos se conservan al reiniciar. Para forzar la recarga del volumen sin recrear contenedores: `docker compose run --rm -e SEED_FORZAR=1 seed`.

Cuentas de prueba (la clave es el valor de `SEED_PASSWORD` del `.env`):

| Rol | Correo |
|---|---|
| Administrador (también Cocina, Finanzas y Cliente) | `nancy@elcortijo.test` |
| Cocina | `veronica@elcortijo.test`, `aaron@elcortijo.test` |
| Finanzas (solo ese rol, para probar el 403) | `finanzas@elcortijo.test` |
| Cliente | `cliente1@example.com` a `cliente100000@example.com` |

Pruebas automáticas:

```bash
# Suite de pruebas unitarias y de reglas en Django
docker compose exec backend_django python manage.py test --settings=config.settings_test

# Suite de pruebas de integración y solo lectura en Flask (contra PostgreSQL)
docker compose exec backend_flask python -m unittest discover -s tests -t .
```

## 12. Despliegue planteado (no aplicado)

> **Estado:** el despliegue no se aplicó. Lo que sigue es el diseño propuesto; las direcciones
> no están publicadas y el sistema solo se ejecuta con Docker Compose en local (ver
> [sección 11](#11-cómo-ejecutarlo)).

Se plantea desplegar el sistema en una instancia AWS EC2 con Docker Compose. Nginx sería la
única entrada, atendería HTTPS y repartiría las peticiones según el subdominio. Los
subdominios se administrarían en FreeDNS y apuntarían a la IP elástica de la instancia.

| Dirección prevista | Destino |
|---|---|
| `elcortijo.chickenkiller.com` | React: aplicación |
| `elcortijoadmin.chickenkiller.com` | React: panel de administración |
| `elcortijodjango.chickenkiller.com` | Django |
| `elcortijoflask.chickenkiller.com` | Flask |

![Diagrama de despliegue planteado](docs/diagramas/despliegue/Diagrama_De_Despliegue.png)

Para que los tres métodos de ingreso (usuario y contraseña, Google y GitHub) funcionen en
producción habría que configurar `BACKEND_PUBLIC_URL`, el CORS y registrar los callbacks en
los proveedores. El canje de código de un solo uso (`POST /api/auth/canjear-codigo`) ya está
implementado. El detalle está en el
[diagrama de despliegue](docs/diagramas/despliegue/Diagrama_De_Despliegue.md).

## 13. Limitaciones conocidas

- El sistema no está desplegado en internet: no hay HTTPS ni subdominios activos, y el ingreso
  con Google y GitHub no se ha probado en producción.
- El servidor previsto solo puede permanecer encendido 3 horas por sesión. Cuando se despliegue,
  antes de la defensa habrá que iniciar la instancia EC2, verificar los contenedores
  (`docker compose ps`, con `seed` en estado `Exited 0` y servicios activos) y comprobar la
  respuesta HTTPS de los cuatro subdominios y los flujos de autenticación.
- Las pruebas de Django corren sobre SQLite en memoria (`config.settings_test`), no sobre PostgreSQL: la
  reserva atómica de porciones (RN-14) no se ha probado con dos compras simultáneas en PostgreSQL. Las pruebas de
  Flask sí usan PostgreSQL, pero firman el token a mano en lugar de pedirlo a Django.
- Los tiempos de las consultas principales con 100 000 registros (`EXPLAIN ANALYZE`) aún no se han medido ni guardado.
- Con HS256, quien conozca la clave puede firmar tokens; que solo Django firme es una
  convención del proyecto.
- Un token de acceso no se puede revocar antes de vencer, y si cambian los roles de un
  usuario, el token anterior los conserva hasta que venza.
- El pago por QR es simulado; los reembolsos se registran en el sistema, pero la devolución
  del dinero ocurre fuera de él.
- El volumen es una prueba de rendimiento (unos 91 pedidos por día), más de lo que atiende hoy el
  restaurante. Los clientes y sus datos son inventados.
- Por alcance temporal del desarrollo, se completaron a plenitud las historias **HU-00**, **HU-01 a HU-13** y **HU-18**; las funcionalidades correspondientes a **HU-14, HU-15, HU-16, HU-17, HU-19 y HU-20** quedan planificadas para la siguiente iteración.

## 14. Documentación

**Análisis y reglas**
- [Reglas de negocio](REGLAS.md): origen, validación, respuesta de la API y prueba de cada regla
- [Máquinas de estados](docs/diagramas/maquina-estados/Maquina_de_Estados.md)
- [Historias de usuario](docs/historias/HISTORIAS.md)
- [Trazabilidad](docs/TRAZABILIDAD.md), resumida en la [sección 15](#15-estado-de-implementación-y-trazabilidad-por-historias-de-usuario)

**Entrevistas**
- [Personas entrevistadas](docs/entrevistas/encuestados.md)
- [Preguntas](docs/entrevistas/preguntas.md)
- [Respuestas](docs/entrevistas/respuestas.md)
- [Evidencias](docs/entrevistas/muestras.md)

**Decisiones**
- [Reparto entre Django y Flask](docs/decisiones/Decision_Django_Flask.md)
- [Autenticación compartida](docs/decisiones/Decision_Autenticacion.md)
- [Generación de datos de volumen](docs/decisiones/Decision_Generacion_De_Datos.md)

**Diseño técnico**
- [Diagrama de componentes](docs/diagramas/diagramas-componentes/Diagrama_De_Componentes.md)
- [Flujo de autenticación](docs/diagramas/flujo-autenticacion/Diagrama_De_Autenticacion.md)
- [Diagrama de despliegue](docs/diagramas/despliegue/Diagrama_De_Despliegue.md)
- [Modelo de datos](docs/diagramas/base-de-datos/Base_de_Datos.md)
- [Contrato de la API](docs/api/Contrato_API.md), resumido en la [sección 9](#9-arquitectura)

**Gestión**
- [Tablero de GitHub Projects](https://github.com)
- [Informe de lo que salió mal](docs/INFORME_PROBLEMAS.md) (resumen en la [sección 16](#16-informe-de-lo-que-salió-mal))

## 15. Estado de implementación y trazabilidad por historias de usuario

La tabla conecta, para cada historia implementada, la entrevista de origen, sus reglas o rol,
su issue, su Pull Request, los endpoints y las pruebas. Las historias pendientes y la relación
de cada regla con sus historias están en [Trazabilidad](docs/TRAZABILIDAD.md).

| Entrevista | Historia | Rol / Reglas | Issue | Pull Request | Endpoints | Pruebas |
|---|---|---|---|---|---|---|
| Relacionada con E1: P7, P8, P9, P12, P13 y P14; E2: P2 y P8; E3: P3 y P7 | HU-00: Base de datos, volumen y Docker | Todos los roles (esquema SQL, permisos y seed) | Sin issue identificado | [#40](https://github.com/Nov-222/AWI_Examen_Final/pull/40) (rama `base-de-datos`) | Infraestructura y carga inicial | `db/seed/seed.py` (verificación de coherencia) |
| Relacionada con E1: P11; E3: P2 | HU-01: Ingresar al sistema | Todos los roles | [#23](https://github.com/Nov-222/AWI_Examen_Final/issues/23) | [#41](https://github.com/Nov-222/AWI_Examen_Final/pull/41) | `POST /api/auth/login`, `POST /api/auth/refresh`, `POST /api/auth/canjear-codigo`, `GET /api/auth/oauth/<proveedor>/login`, `GET /api/auth/oauth/<proveedor>/callback` | `test_login.py`, `test_oauth.py`, `test_refresco.py`, `test_tokens.py` |
| Relacionada con E1: P2 y P11; E3: P2 y P10 | HU-02: Registrarse como cliente | Cliente | [#24](https://github.com/Nov-222/AWI_Examen_Final/issues/24) | [#42](https://github.com/Nov-222/AWI_Examen_Final/pull/42) | `POST /api/auth/registro`, `PATCH /api/cuenta/perfil` | `test_registro.py`, `test_perfil.py` |
| Relacionada con E3: P2 y P10 | HU-03: Ver mi cuenta y cerrar sesión | Todos los roles | [#25](https://github.com/Nov-222/AWI_Examen_Final/issues/25) | [#43](https://github.com/Nov-222/AWI_Examen_Final/pull/43) | `GET /api/cuenta`, `POST /api/auth/logout` | `test_sesion.py` |
| E1: P2, P4 y P11; E2: P6 y P9 | HU-04: Ver el menú | Cliente (`RN-04`, `RN-13`) | [#26](https://github.com/Nov-222/AWI_Examen_Final/issues/26) | [#44](https://github.com/Nov-222/AWI_Examen_Final/pull/44) | `GET /api/menu` | `test_menu.py` |
| E1: P2; E2: P7; E3: P8 | HU-05: Armar el carrito | Cliente (`RN-01`, `RN-05`, avisos `RN-02`, `RN-13`) | [#27](https://github.com/Nov-222/AWI_Examen_Final/issues/27) | [#45](https://github.com/Nov-222/AWI_Examen_Final/pull/45) | `GET /api/menu` (parámetros de configuración) | `test_carrito.py` |
| E1: P4, P5, P8 y P9; E2: P2, P8 y P10; E3: P8 y P9; rel. E1: P12 | HU-06: Finalizar la compra | Cliente (`RN-01`, `RN-02`, `RN-04`, `RN-05`, `RN-13`, `RN-14`) | [#28](https://github.com/Nov-222/AWI_Examen_Final/issues/28) | [#46](https://github.com/Nov-222/AWI_Examen_Final/pull/46) | `POST /api/pedidos` | `test_pedido.py` |
| Relacionada con E1: P11; E3: P2 | HU-07: Ver mi historial de compras | Cliente (propiedad de recurso) | [#29](https://github.com/Nov-222/AWI_Examen_Final/issues/29) | [#47](https://github.com/Nov-222/AWI_Examen_Final/pull/47) | `GET /api/mis-pedidos`, `GET /api/mis-pedidos/<id>` | `test_historial.py` (Django) |
| E1: P3; E2: P1 y P3; E3: P1 y P2 | HU-08: Ver los pedidos en cocina | Cocina | [#30](https://github.com/Nov-222/AWI_Examen_Final/issues/30) | [#48](https://github.com/Nov-222/AWI_Examen_Final/pull/48) | `GET /api/cocina/pedidos`, `GET /api/cocina/pedidos/<id>` | `test_cocina.py` |
| E2: P1, P3 y P5; E3: P1 y P2 | HU-09: Cambiar el estado de un pedido | Cocina (`RN-01`, `RN-10`, `RN-16`) | [#31](https://github.com/Nov-222/AWI_Examen_Final/issues/31) | [#54](https://github.com/Nov-222/AWI_Examen_Final/pull/54) | `PATCH /api/cocina/pedidos/<id>/estado` | `test_estado.py` |
| E1: P4 y P8; E3: P5; rel. E2: P9 | HU-10: Abrir y cerrar el local | Cocina (`RN-07`, `RN-08`, `RN-09`, `RN-13`) | [#32](https://github.com/Nov-222/AWI_Examen_Final/issues/32) | [#55](https://github.com/Nov-222/AWI_Examen_Final/pull/55) | `GET /api/cocina/local`, `POST /api/cocina/local/abrir`, `POST /api/cocina/local/cerrar` | `test_local.py` |
| E2: P6 y P9 | HU-11: Habilitar y deshabilitar platos | Cocina (`RN-03`, `RN-04`) | [#33](https://github.com/Nov-222/AWI_Examen_Final/issues/33) | [#56](https://github.com/Nov-222/AWI_Examen_Final/pull/56) | `GET /api/cocina/platos`, `PATCH /api/cocina/platos/<id>` | `test_plato.py` |
| Relacionada con E1: P7; E2: P2, P6 y P8 | HU-12: Registrar las porciones del día | Cocina (`RN-14`, `RN-15`) | [#34](https://github.com/Nov-222/AWI_Examen_Final/issues/34) | [#57](https://github.com/Nov-222/AWI_Examen_Final/pull/57) | `GET /api/cocina/porciones`, `PATCH /api/cocina/porciones/<plato_id>` | `test_porcion.py` |
| Relacionada con E1: P8 y P13 | HU-13: Ver el historial general | Finanzas (solo lectura en Flask) | [#35](https://github.com/Nov-222/AWI_Examen_Final/issues/35) | [#58](https://github.com/Nov-222/AWI_Examen_Final/pull/58) | `GET /api/finanzas/pedidos` | `backend_flask/tests/test_historial.py` |
| E1: P13 | HU-18: Ver las métricas | Administrador (solo lectura en Flask) | [#49](https://github.com/Nov-222/AWI_Examen_Final/issues/49) | [#59](https://github.com/Nov-222/AWI_Examen_Final/pull/59) | `GET /api/finanzas/metricas` | `backend_flask/tests/test_metricas.py` |

## 16. Informe de lo que salió mal

El detalle completo (qué pasó, por qué pasó, cómo se solucionó y qué se haría distinto) está en
[INFORME_PROBLEMAS.md](INFORME_PROBLEMAS.md). Este es el resumen.

| # | Problema | Efecto en el proyecto |
|---|---|---|
| 1 | **Mala organización del tiempo.** El responsable desarrolló el sistema en tres días (del 2026-12-13, fecha de las entrevistas, al 2026-12-16, día de la presentación) y no completó todas las historias de usuario | Se completaron HU-00, HU-01 a HU-13 y HU-18; quedaron pendientes HU-14, 15, 16, 17, 19 y 20 |
| 2 | **Sacrificio de historias el día de la presentación.** Por falta de tiempo se decidió no entregar a medias las historias restantes | Requisito 7 parcial (1 de 3 vistas de administración), RN-11 sin implementar y requisito 11 (despliegue) no cumplido |
| 3 | **Uso excesivo de los archivos de contexto (Artefactos).** Se invirtió demasiado tiempo en escribir y mantener `ARTEFACTO.md`, `ARTEFACTO_2.md` y `PENDIENTES.md` | Menos tiempo para las historias; documentación de apoyo que quedó atrasada respecto del código |

Además, la revisión final del repositorio encontró cifras y descripciones desactualizadas, y
falta el README. Todo
está en el informe de lo que salió mal.