# Contrato de la API

Endpoints implementados en la rama `main`, con sus datos de entrada, salida y códigos de respuesta.

Contenido: [Convenciones](#1-convenciones), [Acceso](#2-acceso-y-cuenta-django), [Cliente](#3-cliente-django), [Cocina](#4-cocina-django), [Finanzas y métricas](#5-finanzas-y-métricas-flask), [Errores](#6-catálogo-de-errores), [Resumen](#7-resumen).

## 1. Convenciones

| Tema | Regla |
|---|---|
| Base | `/api`, en el mismo origen que React. Nginx envía `/api/finanzas/` a Flask y el resto de `/api/` a Django |
| Formato | JSON de entrada y de salida (`Content-Type: application/json`) |
| Autenticación | `Authorization: Bearer <access_token>` |
| Token | JWT HS256. Lo firma Django; lo verifican Django y Flask |
| Dinero | Texto con dos decimales, en bolivianos: `"40.00"` |
| Fecha y hora | ISO 8601 en hora de La Paz: `"2026-12-16T17:53:58-04:00"`. Fecha `AAAA-MM-DD`, hora `HH:MM` |
| Estados | `pendiente`, `en_preparacion`, `preparado`, `recogido`, `no_recogido`, `reembolsado` |
| Roles | `cliente`, `cocina`, `finanzas`, `administrador` |
| Listas paginadas | Entrada `page` y `page_size`. Salida `{ "results": [], "count": 0, "page": 1, "page_size": 10 }` |
| Barra final | Las rutas no llevan `/` al final |

Los campos que terminan en `?` son opcionales.

### Formato de error

```json
{ "code": "AUTH-06", "description": "No tienes permiso para esta acción." }
```

### Errores comunes

No se repiten en cada endpoint.

| HTTP | `code` | Cuándo | Aplica a |
|---|---|---|---|
| 401 | `AUTH-05` | Falta el token, es inválido, venció o es de refresco | Endpoints con rol o con sesión |
| 403 | `AUTH-06` | El rol no tiene permiso | Endpoints con rol |
| 405 | `HTTP-405` | Método no permitido | Todos |
| 400 | `VAL-01` | El cuerpo no es un objeto JSON válido | Endpoints que leen cuerpo |

## 2. Acceso y cuenta (Django)

### Respuesta de sesión

La usan el inicio de sesión, el canje de código y el registro.

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "Bearer",
  "expires_in": 600,
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "usuario": {
    "id": 1,
    "nombre": "Nancy Pamela",
    "apellido_paterno": "Lara",
    "email": "nancy@elcortijo.test",
    "roles": ["administrador", "cliente", "cocina", "finanzas"],
    "perfil_completo": true
  }
}
```

### POST /api/auth/login

- Historia: HU-01. Público.
- Entrada: `{ "email": "...", "password": "..." }`
- Salida 200: respuesta de sesión.
- Errores: 400 `VAL-02` (falta un campo); 401 `AUTH-01` (credenciales incorrectas o usuario inactivo).

### POST /api/auth/refresh

- Historia: HU-01. Exige un token de refresco vigente.
- Entrada: `{ "refresh_token": "..." }`
- Salida 200: respuesta de sesión **sin** `refresh_token`.
- Errores: 400 `VAL-02`; 401 `AUTH-02` (inválido, vencido o revocado).

### POST /api/auth/canjear-codigo

- Historia: HU-01. Público. Cambia por tokens el código de un solo uso de Google o GitHub (dura 60 segundos).
- Entrada: `{ "codigo": "..." }`
- Salida 200: respuesta de sesión.
- Errores: 400 `VAL-02`; 401 `AUTH-03` (inválido, vencido o ya usado).

### GET /api/auth/oauth/{proveedor}/login

- Historia: HU-01. Público. `proveedor`: `google` o `github`.
- Salida 302: redirige al proveedor con un `state` firmado.
- Errores: 404 `HTTP-404` (proveedor desconocido).

### GET /api/auth/oauth/{proveedor}/callback

- Historia: HU-01. Lo llama el proveedor, no React.
- Entrada (consulta): `code`, `state`
- Salida 302 correcta: `<FRONTEND_URL>/auth/callback?codigo=...`
- Salida 302 con error: `<FRONTEND_URL>/auth/callback?error=AUTH-04` (falló el proveedor, `state` inválido o correo sin verificar) o `?error=AUTH-01` (usuario inactivo).
- Errores: 404 `HTTP-404` (proveedor desconocido).

### POST /api/auth/registro

- Historia: HU-02. Público. Siempre crea un usuario `cliente`.
- Entrada:

| Campo | Obligatorio | Validación |
|---|---|---|
| `nombre`, `apellido_paterno` | Sí | Máximo 60 |
| `apellido_materno` | No | Máximo 60 |
| `email` | Sí | Formato de correo, máximo 120 |
| `telefono` | Sí | 8 dígitos que empiezan con 6 o 7; admite espacios y guiones |
| `nit` | No | Máximo 20 |
| `password` | Sí | Mínimo 8 caracteres |

- Salida 201: respuesta de sesión.
- Errores: 400 `VAL-02`; 409 `REG-01` (correo repetido).

### POST /api/auth/logout

- Historia: HU-03. No exige token de acceso, porque puede haber vencido.
- Entrada: `{ "refresh_token": "..." }`
- Salida 200: `{}`. Repetirlo no es un error.
- Errores: 400 `VAL-02`; 401 `AUTH-02`.

### GET /api/cuenta

- Historia: HU-03. Cualquier rol; siempre la cuenta del token.
- Salida 200: `{ "usuario": { id, nombre, apellido_paterno, apellido_materno, email, telefono, nit, roles, perfil_completo } }`. La respuesta lleva `Cache-Control: no-store`.
- Errores: 401 `AUTH-05` (incluye usuario inactivo).

### PATCH /api/cuenta/perfil

- Historia: HU-02. Rol: `cliente`. Solo modifica la cuenta del token.
- Entrada: `{ "telefono": "71234567", "apellido_paterno"?: "..." }`. `apellido_paterno` es obligatorio si la cuenta no lo tiene, y se ignora si ya lo tiene.
- Salida 200: `{ "usuario": { id, nombre, apellido_paterno, email, roles, perfil_completo } }`
- Errores: 400 `VAL-02`.

## 3. Cliente (Django)

Todos exigen rol `cliente` y perfil completo (403 `PERFIL-01` si falta teléfono o apellido).

### GET /api/menu

- Historia: HU-04, HU-05.

| Consulta | Valores | Por defecto |
|---|---|---|
| `nombre` | Texto a buscar | vacío |
| `ordering` | `nombre`, `-nombre`, `precio`, `-precio` | `nombre` |
| `page` | 1 a 100000 | 1 |
| `page_size` | 1 a 50 | 10 |

- Salida 200:

```json
{
  "local_abierto": true,
  "fecha": "2026-12-16",
  "max_platos_pedido": 10,
  "hora_minima_recojo": "18:24",
  "results": [
    { "id": 3, "nombre": "Chicharron de Chancho", "descripcion": "Trozos de cerdo...",
      "precio": "55.00", "habilitado": true, "porciones_disponibles": 0, "se_puede_agregar": false }
  ],
  "count": 8, "page": 1, "page_size": 10
}
```

`hora_minima_recojo` es `null` si ya no queda una hora válida en el día.

- Errores: 400 `VAL-02`; 403 `PERFIL-01`.

### POST /api/pedidos

- Historia: HU-06.
- Entrada:

```json
{ "platos": [ { "plato_id": 1, "cantidad": 2 } ], "modificaciones": "Sin aji", "hora_recojo": "13:30" }
```

| Campo | Validación |
|---|---|
| `platos` | De 1 a 50 líneas, sin platos repetidos. `plato_id` de 1 a 32767; `cantidad` de 1 a 1000 |
| `modificaciones` | Opcional. Máximo 300 caracteres |
| `hora_recojo` | `HH:MM` de hoy, hora de La Paz |

- Salida 201:

```json
{
  "id": 100001, "estado": "pendiente", "pagado": true,
  "hora_recojo": "23:59", "modificaciones": "Sin aji", "total": "80.00",
  "platos": [ { "plato_id": 1, "nombre": "Fricase", "cantidad": 2, "precio_unitario": "40.00", "subtotal": "80.00" } ]
}
```

- Errores, en el orden en que se comprueban después del formato:

| HTTP | `code` | Motivo |
|---|---|---|
| 400 | `VAL-02` | Formato incorrecto |
| 403 | `PERFIL-01` | Perfil incompleto |
| 422 | `RN-13` | Local cerrado |
| 404 | `PED-01` | Un plato no existe |
| 422 | `RN-04` | Plato deshabilitado |
| 422 | `RN-02` | Supera el máximo de platos |
| 422 | `RN-05` | Recojo a menos de 30 minutos |
| 422 | `RN-14` | No alcanzan las porciones |

Si hay un error no queda pedido ni porciones reservadas.

### GET /api/mis-pedidos

- Historia: HU-07. Solo los pedidos del usuario del token.

| Consulta | Valores | Por defecto |
|---|---|---|
| `estado` | Un estado | todos |
| `ordering` | `creado_en`, `-creado_en` | `-creado_en` |
| `page` | 1 a 100000 | 1 |
| `page_size` | 1 a 50 | 10 |

- Salida 200: lista paginada de pedidos:

```json
{
  "id": 100001, "estado": "pendiente", "pagado": true,
  "creado_en": "2026-12-16T17:53:58-04:00", "fecha_recojo": "2026-12-16", "hora_recojo": "23:59",
  "modificaciones": "Sin aji", "total": "80.00",
  "platos": [ { "plato_id": 1, "nombre": "Fricase", "cantidad": 2, "precio_unitario": "40.00", "subtotal": "80.00" } ]
}
```

- Errores: 400 `VAL-02`; 403 `PERFIL-01`.

### GET /api/mis-pedidos/{id}

- Historia: HU-07.
- Salida 200: un pedido, con el formato anterior.
- Errores: 403 `PERFIL-01`; 403 `PED-02` (es de otro cliente); 404 `PED-03`.

## 4. Cocina (Django)

### GET /api/cocina/pedidos

- Historia: HU-08. Rol: `cocina`.
- Salida 200: pedidos de la jornada de hoy en cuatro columnas.

```json
{
  "fecha": "2026-12-16",
  "local_abierto": true,
  "columnas": [
    { "id": "pendiente", "count": 1, "results": [
      { "id": 100001, "estado": "pendiente", "cliente": "Nancy Pamela Lara",
        "fecha_recojo": "2026-12-16", "hora_recojo": "23:59",
        "unidades": 2, "total": "80.00", "con_modificaciones": true } ] }
  ]
}
```

Columnas: `pendiente`, `en_preparacion`, `preparado` (hasta 50 pedidos cada una, por hora de recojo) y `finalizados`, que agrupa `recogido` y `no_recogido` (hasta 20, los más recientes). `count` es el total real.

### GET /api/cocina/pedidos/{id}

- Historia: HU-08. Rol: `cocina`.
- Salida 200: `{ id, estado, pagado, creado_en, fecha_recojo, hora_recojo, modificaciones, total, platos: [...], cliente: { nombre, telefono } }`
- Errores: 404 `PED-03`.

### PATCH /api/cocina/pedidos/{id}/estado

- Historia: HU-09. Rol: `cocina`.
- Entrada: `{ "estado": "en_preparacion" }`
- Transiciones: `pendiente` a `en_preparacion`, a `preparado`, a `recogido`.
- Salida 200: `{ "id": 100001, "estado": "en_preparacion", "advertencia": null }`. `advertencia` lleva un texto cuando hay más de 6 platos en preparación (RN-16).
- Errores: 400 `VAL-02` (falta `estado`); 404 `PED-03`; 422 `RN-01` (el cuerpo incluye `modificaciones`); 422 `RN-10` (el pedido está `recogido`); 422 `PED-04` (transición no permitida).

### GET /api/cocina/local

- Historia: HU-10. Rol: `cocina`.
- Salida 200: `{ "local_abierto": false, "platos_deshabilitados": [ { "id": 2, "nombre": "..." } ], "sin_terminar": 0, "preparados": 0 }`

### POST /api/cocina/local/abrir

- Historia: HU-10. Rol: `cocina`.
- Entrada: `{ "habilitar"?: [2, 5] }`, ids de platos deshabilitados que se vuelven a habilitar (RN-09).
- Salida 200: `{ "local_abierto": true, "habilitados": 0 }`
- Errores: 400 `VAL-02`; 422 `LOC-01` (ya está abierto).

### POST /api/cocina/local/cerrar

- Historia: HU-10. Rol: `cocina`. Sin cuerpo.
- Salida 200: `{ "local_abierto": false, "no_recogidos": 0 }` (RN-08).
- Errores: 422 `LOC-02` (ya está cerrado); 422 `RN-07` (hay pedidos `pendiente` o `en_preparacion`).

### GET /api/cocina/platos

- Historia: HU-11. Roles: `cocina`, `administrador`.

| Consulta | Valores | Por defecto |
|---|---|---|
| `nombre` | Máximo 80 caracteres | vacío |
| `habilitado` | `true`, `false` | todos |
| `page` | 1 a 100000 | 1 |
| `page_size` | 1 a 50 | 20 |

- Salida 200: lista paginada de `{ id, nombre, descripcion, precio, habilitado }`.
- Errores: 400 `VAL-02`.

### PATCH /api/cocina/platos/{id}

- Historia: HU-11. Roles: `cocina`, `administrador`.
- Entrada: `{ "habilitado": false }`
- Salida 200: `{ id, nombre, descripcion, precio, habilitado }`
- Errores: 400 `VAL-02`; 404 `PLATO-01`.

### GET /api/cocina/porciones

- Historia: HU-12. Roles: `cocina`, `administrador`.
- Consulta: `nombre` (máximo 80), `page` (1 a 100000), `page_size` (1 a 50, por defecto 20).
- Salida 200:

```json
{
  "fecha": "2026-12-16", "local_abierto": false,
  "results": [ { "plato_id": 3, "nombre": "Chicharron de Chancho", "habilitado": true,
    "porciones_totales": null, "porciones_reservadas": 0, "porciones_disponibles": 0 } ],
  "count": 8, "page": 1, "page_size": 20
}
```

`porciones_totales` es `null` si todavía no se registraron hoy.

- Errores: 400 `VAL-02`.

### PATCH /api/cocina/porciones/{id}

- Historia: HU-12. Roles: `cocina`, `administrador`. `{id}` es el del plato.
- Entrada: `{ "porciones_totales": 20 }`, entero de 0 a 10000.
- Salida 200: `{ plato_id, nombre, habilitado, porciones_totales, porciones_reservadas, porciones_disponibles }`
- Errores: 400 `VAL-02`; 422 `RN-15` (local abierto); 404 `PLATO-01`; 422 `POR-01` (menos que las ya reservadas).

## 5. Finanzas y métricas (Flask)

Solo lectura: únicamente `GET`.

Filtro de fechas común: `fecha` (un día) **o** `desde` y `hasta` (rango con ambos extremos), en formato `AAAA-MM-DD` y entre los años 1900 y 2200. Combinar `fecha` con un rango, o `desde` posterior a `hasta`, responde 400 `VAL-02`.

### GET /api/finanzas/pedidos

- Historia: HU-13. Roles: `finanzas`, `administrador`.

| Consulta | Valores | Por defecto |
|---|---|---|
| `fecha`, `desde`, `hasta` | Fecha | sin filtro |
| `estado` | Un estado | todos |
| `ordering` | `creado_en`, `total`, `cliente`, `estado`, con `-` para descendente | `-creado_en` |
| `page` | 1 a 100000 | 1 |
| `page_size` | 1 a 100 | 20 |

- Salida 200:

```json
{
  "results": [ { "id": 100001, "creado_en": "2026-12-16T17:53:58-04:00",
    "cliente": "Nancy Pamela Lara Pradel", "estado": "recogido", "total": "80.00" } ],
  "count": 100001, "page": 1, "page_size": 20
}
```

- Errores: 400 `VAL-02`; 500 `HTTP-500` (error inesperado).

### GET /api/finanzas/metricas

- Historia: HU-18. Rol: `administrador`.
- Consulta: `fecha`, o `desde` y `hasta`. Sin filtro, todo el historial.
- Salida 200:

```json
{
  "ingresos": "10311446.00",
  "total_platos_vendidos": 237925,
  "plato_mas_vendido": { "id": 6, "nombre": "Keperi", "cantidad": 29917 },
  "plato_menos_vendido": { "id": 2, "nombre": "Rinon al Jugo", "cantidad": 29436 },
  "platos": [ { "id": 6, "nombre": "Keperi", "cantidad": 29917 } ]
}
```

`platos` incluye todo el catálogo, ordenado por cantidad. Sin ventas en el periodo, `plato_mas_vendido` y `plato_menos_vendido` son `null`.

- Errores: 400 `VAL-02`; 500 `HTTP-500`.

## 6. Catálogo de errores

| `code` | HTTP | Significado |
|---|---|---|
| `VAL-01` | 400 | El cuerpo no es un objeto JSON |
| `VAL-02` | 400 | Un campo o parámetro es inválido |
| `AUTH-01` | 401 | Credenciales incorrectas o usuario inactivo |
| `AUTH-02` | 401 | Token de refresco inválido |
| `AUTH-03` | 401 | Código de acceso inválido o usado |
| `AUTH-04` | en la dirección de retorno | No se pudo ingresar con el proveedor |
| `AUTH-05` | 401 | Sesión inválida o vencida |
| `AUTH-06` | 403 | Sin permiso |
| `PERFIL-01` | 403 | Falta completar el perfil |
| `REG-01` | 409 | Correo ya registrado |
| `PED-01` | 404 | Un plato del pedido no existe |
| `PED-02` | 403 | El pedido es de otro usuario |
| `PED-03` | 404 | El pedido no existe |
| `PED-04` | 422 | Transición de estado no permitida |
| `PLATO-01` | 404 | El plato no existe |
| `LOC-01` | 422 | El local ya está abierto |
| `LOC-02` | 422 | El local ya está cerrado |
| `POR-01` | 422 | Porciones menores que las reservadas |
| `RN-01`, `02`, `04`, `05`, `07`, `10`, `13`, `14`, `15` | 422 | Regla de negocio incumplida (ver `REGLAS.md`). RN-03 responde `AUTH-06` |
| `HTTP-404` | 404 | No existe (Flask, o proveedor OAuth desconocido) |
| `HTTP-405` | 405 | Método no permitido |
| `HTTP-500` | 500 | Error inesperado (Flask) |

Limitación: en Django, una ruta que no existe o un error inesperado responden con la página estándar de Django y no con este formato JSON.

## 7. Resumen

| Método | Ruta | Acceso | Servidor | Historia |
|---|---|---|---|---|
| POST | `/api/auth/login` | público | Django | HU-01 |
| POST | `/api/auth/refresh` | token de refresco | Django | HU-01 |
| POST | `/api/auth/canjear-codigo` | código de un solo uso | Django | HU-01 |
| GET | `/api/auth/oauth/{proveedor}/login` | público | Django | HU-01 |
| GET | `/api/auth/oauth/{proveedor}/callback` | público | Django | HU-01 |
| POST | `/api/auth/registro` | público | Django | HU-02 |
| PATCH | `/api/cuenta/perfil` | cliente | Django | HU-02 |
| GET | `/api/cuenta` | con sesión | Django | HU-03 |
| POST | `/api/auth/logout` | token de refresco | Django | HU-03 |
| GET | `/api/menu` | cliente | Django | HU-04, HU-05 |
| POST | `/api/pedidos` | cliente | Django | HU-06 |
| GET | `/api/mis-pedidos` | cliente | Django | HU-07 |
| GET | `/api/mis-pedidos/{id}` | cliente | Django | HU-07 |
| GET | `/api/cocina/pedidos` | cocina | Django | HU-08 |
| GET | `/api/cocina/pedidos/{id}` | cocina | Django | HU-08 |
| PATCH | `/api/cocina/pedidos/{id}/estado` | cocina | Django | HU-09 |
| GET | `/api/cocina/local` | cocina | Django | HU-10 |
| POST | `/api/cocina/local/abrir` | cocina | Django | HU-10 |
| POST | `/api/cocina/local/cerrar` | cocina | Django | HU-10 |
| GET | `/api/cocina/platos` | cocina, administrador | Django | HU-11 |
| PATCH | `/api/cocina/platos/{id}` | cocina, administrador | Django | HU-11 |
| GET | `/api/cocina/porciones` | cocina, administrador | Django | HU-12 |
| PATCH | `/api/cocina/porciones/{id}` | cocina, administrador | Django | HU-12 |
| GET | `/api/finanzas/pedidos` | finanzas, administrador | Flask | HU-13 |
| GET | `/api/finanzas/metricas` | administrador | Flask | HU-18 |