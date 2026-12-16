# Artefacto de desarrollo: sistema de pedidos El Cortijo

Este archivo es la memoria del proyecto para cualquier IA o persona que continúe el desarrollo. Con `HISTORIAS.md` es todo lo que se necesita leer.

## 0. Instrucciones para la IA

- Lee solo este archivo y `HISTORIAS.md`. No necesitas más documentos.
- Mira primero la sección 13 (estado actual y avisos) y la sección 14 (registro de avance) para saber qué ya existe y no repetirlo.
- Trabaja **una historia (HU) a la vez**, en el orden de la sección 12.
- Cada HU nueva **agrega archivos; no edita los existentes**, salvo los puntos de registro que indica la sección 3.
- Cada regla de negocio que implementes **lleva un comentario `RN-xx` en el código** (sección 5). Sin ese comentario la regla no cuenta como implementada.
- Al terminar una HU, **actualiza este archivo antes de pasar a otra**: sección 11 (reglas), sección 12 (trazabilidad), sección 14 (registro de avance) y sección 13 (estado). Así otra IA puede continuar si se acaban los tokens.
- Si algo no está definido aquí, decide lo más simple, anótalo en la sección 14 como decisión y no lo presentes como si viniera de una entrevista.
- No agregues funciones, roles ni reglas que no estén en `HISTORIAS.md`.
- No ejecutes `docker compose down -v` sin avisar: borra todos los datos. Solo es necesario cuando cambia el esquema.
- Cada HU termina con: rama `feat/hu-XX-nombre`, commits pequeños y un Pull Request con `Closes #N`.

## 1. El proyecto

Aplicación web para recibir y controlar pedidos para recoger de un restaurante pequeño que hoy usa WhatsApp y papel. React + Django + Flask + PostgreSQL, con Docker Compose y Nginx. Se despliega en AWS EC2.

**Decisiones fijas**

- Django opera el negocio y escribe. Flask solo lee y analiza.
- Una sola base PostgreSQL. Django y Flask se conectan con usuarios distintos: Django lee y escribe; Flask solo lee y no ve las tablas de sesiones.
- **El esquema de la base vive en SQL** (`db/init/02-schema.sql`), no en migraciones de Django. Los modelos de Django usan `managed = False`. Un cambio de esquema se hace primero en el SQL, luego en el modelo, y se aplica con `docker compose down -v`.
- El navegador usa **un solo origen**: nginx (contenedor `frontend`) sirve React y reenvía `/api` a Django. No hay CORS.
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
| Flask | Historial general, última jornada, métricas y consulta de auditoría. Solo lee. Creado con HU-13 (historial general); el resto, con sus HU |

## 2. Cómo levantar y probar

Un solo comando levanta todo: `docker compose up -d --build`.

**Orden de arranque:** `db` (crea esquema, catálogo y permisos, solo con el volumen vacío) -> `seed` (carga datos y termina; no hace nada si ya hay pedidos) -> `backend_django` y `backend_flask` -> `frontend`.

| Servicio | Qué es | Dirección |
|---|---|---|
| `frontend` | nginx con React compilado; reenvía `/api/finanzas/` a Flask y el resto de `/api/` a Django | `http://localhost:5173` (variable `WEB_PORT`; en AWS, 80) |
| `backend_django` | gunicorn en el puerto 8000, sin publicar | solo por `http://localhost:5173/api/...` |
| `db` | PostgreSQL 16 | `localhost:5433` desde la PC (DBeaver, psql); dentro de Docker, `db:5432` |
| `seed` | Carga datos de volumen y termina | no tiene dirección |
| `backend_flask` | gunicorn en el puerto 5000, sin publicar | solo por `http://localhost:5173/api/finanzas/...` |

**Comandos**

```
docker compose up -d --build                         levantar todo
docker compose ps                                    estado (seed debe quedar en Exited 0)
docker compose logs backend_django --tail 50         ver errores de Django
docker compose run --rm -e SEED_FORZAR=1 seed        vaciar y recargar los datos de volumen
docker compose down -v                               borrar todo, incluido el volumen de datos
docker compose up -d --force-recreate backend_django aplicar cambios de .env
docker compose exec backend_django python manage.py test --settings=config.settings_test
docker compose logs backend_flask --tail 50           ver errores de Flask
docker compose exec backend_flask python -m unittest discover -s tests -t .      pruebas de Flask (contra PostgreSQL)
```

Si editas `db/seed/seed.py`, ejecuta `docker compose build seed` (el script va dentro de la imagen).

**Variables de entorno** (`.env`, no se sube al repositorio; `.env.example` es la guía)

| Variable | Para qué sirve | Quién la usa |
|---|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Base y su dueño: crea las tablas y carga el seed | `db`, `seed` |
| `DJANGO_DB_USER`, `DJANGO_DB_PASSWORD` | Usuario de Django: lee y escribe | Django |
| `FLASK_DB_USER`, `FLASK_DB_PASSWORD` | Usuario de Flask: solo lectura | Flask |
| `SEED_PASSWORD` | Clave de todos los usuarios de prueba | `seed` |
| `WEB_PORT` | Puerto de entrada | compose |
| `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` | Ajustes propios de Django. La clave nunca se comparte con Flask | Django |
| `BACKEND_PUBLIC_URL`, `FRONTEND_URL` | Dirección pública que escribe el usuario; con ella se arma el callback de OAuth | Django |
| `JWT_SECRET_KEY`, `JWT_ISSUER`, `JWT_EXPIRES_MINUTES`, `JWT_REFRESH_HOURS` | Token. Django firma y Flask verifica (mismas variables) | Django, Flask |
| `GOOGLE_CLIENT_ID/SECRET`, `GITHUB_CLIENT_ID/SECRET` | Claves de las aplicaciones OAuth | Django |

**Regla para Flask:** su servicio en el compose no usa `env_file: .env`: recibe con `environment:` solo `POSTGRES_DB`, `FLASK_DB_*` y `JWT_SECRET_KEY` y `JWT_ISSUER`. Cualquier variable nueva que necesite se agrega ahí, una por una. Si recibiera `DJANGO_DB_PASSWORD`, podría escribir en la base y se perdería la protección.

**Cuentas de prueba** (clave: el valor de `SEED_PASSWORD`)

| Rol | Correo |
|---|---|
| administrador (también cocina, finanzas y cliente) | `nancy@elcortijo.test` |
| cocina | `veronica@elcortijo.test`, `aaron@elcortijo.test` |
| finanzas (solo ese rol, para probar 403) | `finanzas@elcortijo.test` |
| cliente | `cliente1@example.com` hasta `cliente100000@example.com` |

**OAuth (Google y GitHub)**

- Dirección de retorno registrada en cada proveedor: `<BACKEND_PUBLIC_URL>/api/auth/oauth/<google|github>/callback`. En local: `http://localhost:5173/api/auth/oauth/<proveedor>/callback`.
- GitHub: usar "OAuth App" (no "GitHub App"), sin device flow ni comodines. Solo admite una dirección por aplicación: producción necesita otra aplicación.
- Google: mientras esté en modo Pruebas solo entran los correos agregados como usuarios de prueba. Para que entre cualquiera hay que publicarla (permisos básicos, sin verificación). Fuera de `localhost` exige HTTPS.

## 3. Estructura del repositorio y convenciones

```
docker-compose.yml  .env.example  .gitattributes  .gitignore
db/
  init/        01-roles.sh  02-schema.sql  03-catalogo.sql  04-permisos.sh   (solo con volumen vacío)
  seed/        Dockerfile  requirements.txt  seed.py
docs/          decisiones/  diagramas/  entrevistas/  historias/
backend_django/
  Dockerfile  manage.py  requirements.txt
  config/                      settings.py, urls.py, wsgi.py, settings_test.py, test_runner.py
  api/
    models/                    un archivo por tema (usuario.py, sesion.py); se registra en models/__init__.py
    comun/                     errores.py, http.py, tokens.py (lo que usan todas las HU)
    integraciones/             clientes de servicios externos (oauth_cliente.py)
    repositorios/              <tema>_repositorio.py: consultas y escrituras, sin reglas
    servicios/                 <tema>_servicio.py: reglas y transacciones
    rutas/                     <tema>_rutas.py: reciben y validan el formato; se descubren solas
    reglas.py                  (se crea con la primera RN) una función por regla, constantes arriba
    tests/                     test_<tema>.py y base.py
backend_flask/
  Dockerfile  requirements.txt  wsgi.py
  api/
    config.py                  variables de entorno (solo FLASK_DB_*, JWT_*)
    comun/                     errores.py, http.py, tokens.py (solo verifica), autenticacion.py, base_datos.py (solo lectura)
    repositorios/              <tema>_repositorio.py: SQL con parametros, sin reglas
    servicios/                 <tema>_servicio.py
    rutas/                     <tema>_rutas.py: cada archivo expone un `blueprint`; se descubren solas
  tests/                       test_<tema>.py y base.py; corren contra el PostgreSQL de Docker
frontend/
  Dockerfile  nginx.conf  vite.config.js  package.json
  src/
    repositorios/              <tema>Repositorio.js: llamadas a la API (clienteHttp.js es la base)
    servicios/                 <tema>Servicio.js: lógica del cliente
    contextos/                 estado compartido (SesionContexto.jsx)
    rutas/modulos/             <tema>Rutas.jsx: lista de { path, element, protegida?, roles? }; se descubren solas
    paginas/<tema>/            una carpeta por tema, una página por archivo
    componentes/               piezas reutilizables sin lógica de negocio (Boton, Campo, Aviso...)
    configuracion/ utilidades/ datos fijos y funciones puras
    estilos/                   base/, componentes/ y paginas/: un .css por bloque BEM; se registra en estilos/index.css
```

**Puntos de registro** (lo único existente que una HU nueva puede editar): `models/__init__.py` (+1 línea), `estilos/index.css` (+1 `@import`), y este archivo.

**Convenciones**

- **Flujo en ambos lados:** ruta/página -> servicio -> repositorio. Una capa solo llama a la de abajo. Las rutas validan token, rol y formato, y no tienen reglas ni consultas. Los repositorios no tienen reglas.
- **Reglas en un solo módulo de Django** (`api/reglas.py`), con una función por regla y los valores en constantes: `MINUTOS_MINIMOS_RECOJO = 30` y `PLATOS_ADVERTENCIA = 6`. El máximo de platos por pedido sale de `configuracion`. Cambiar una regla es cambiar ese módulo, sin tocar rutas ni React. React no copia los valores: los pide a la API.
- **Una prueba automática por regla**, llamada `test_rn_XX_<descripcion>`.
- **Estados siempre en minúscula** y con guion bajo en la base de datos y en la API: `pendiente`, `en_preparacion`, `preparado`, `recogido`, `no_recogido`, `reembolsado`. El texto que ve el usuario lleva mayúscula inicial y espacios ("En preparación"). Estados del local: `abierto` y `cerrado`.
- **Roles en minúscula** en la base de datos y en el token.
- **Errores en JSON:** `{"code": "RN-05", "description": "texto claro"}`. Códigos de acceso: `AUTH-01` a `AUTH-06`; de registro: `REG-01`; de perfil: `PERFIL-01`; de formato: `VAL-01` y `VAL-02`; de pedidos: `PED-01` (plato inexistente, 404), `PED-02` (pedido de otro cliente, 403) y `PED-03` (pedido inexistente, 404); de platos: `PLATO-01` (plato inexistente, 404); de porciones: `POR-01` (menos que las reservadas, 422).
- **Códigos HTTP:** 401 sin token válido; 403 sin permiso por rol o por propiedad; 404 si no existe; **422 cuando se viola una regla de negocio o una transición**, con el código de la regla en `code`.
- **Listas:** parámetros `page`, `page_size`, `ordering` y los filtros de cada vista. Respuesta con `results`, `count`, `page` y `page_size`.
- **Nombres:** archivos de Python en snake_case; de JavaScript en camelCase y componentes en PascalCase. Estilos con BEM, un bloque por archivo, sin estilos dentro de los componentes.
- **Ejemplo de HU nueva (menú, HU-04):** `models/menu.py` (+1 línea en `models/__init__.py`), `repositorios/menu_repositorio.py`, `servicios/menu_servicio.py`, `rutas/menu_rutas.py`; `repositorios/menuRepositorio.js`, `servicios/menuServicio.js`, `paginas/menu/Menu.jsx`, `rutas/modulos/menuRutas.jsx`, `estilos/paginas/menu.css` (+1 `@import`).

## 4. Cambios de esquema

El esquema se aplica solo con el volumen vacío. Para cambiarlo: editar `db/init/02-schema.sql`, actualizar el modelo en `api/models/`, si la tabla es nueva darle permisos en `04-permisos.sh` (si Flask no debe verla, `REVOKE`), actualizar el `TRUNCATE` de `seed.py` si la tabla referencia a otra de volumen, y actualizar `docs/diagramas/base-de-datos/`. Luego `docker compose down -v` y levantar de nuevo.

## 5. Cómo se marca una regla de negocio en el código

Toda regla `RN-xx` queda localizable con un solo comando: `grep -rn "RN-05" backend_django frontend/src db`.

**1. Donde se define (`api/reglas.py`):** un bloque de comentario encima de la función, con la regla, de dónde viene y cómo responde.

```python
# RN-05: la hora de recojo es al menos 30 minutos despues de crear el pedido.
# Origen: HU-05, HU-06. Respuesta: 422 con code "RN-05". Prueba: tests/test_reglas.py::test_rn_05_...
def validar_hora_recojo(hora_recojo, ahora):
    if hora_recojo < ahora + timedelta(minutes=MINUTOS_MINIMOS_RECOJO):
        raise ApiError("RN-05", ...)
```

**2. Donde se usa (servicio):** una línea de comentario con el código en cada llamada.

```python
    reglas.validar_hora_recojo(datos.hora_recojo, ahora)   # RN-05
```

**3. En la prueba:** el nombre incluye el código y el texto de la prueba también.

```python
def test_rn_05_rechaza_recojo_antes_de_30_minutos(self):
    """RN-05: la hora de recojo debe ser 30 minutos o mas despues de la compra."""
```

**4. En SQL:** si la regla tiene una restricción en la base, un comentario `-- RN-xx` en `02-schema.sql`.

**5. En React:** React no valida reglas por su cuenta (las decide el servidor). Donde muestra el error o la advertencia de una regla, `// RN-xx` en esa línea.

Después de implementar, completa la fila de la regla en la sección 11 con el archivo y la función exactos.

## 6. Autenticación y token

Django es el único que **firma** tokens. Flask solo los **verifica**.

- **Algoritmo:** JWT con HS256 (clave compartida).
- **Contenido del token de acceso:**

| Campo | Contenido |
|---|---|
| `sub` | Id del usuario, como texto |
| `username` | Correo o nombre de usuario |
| `roles` | Lista de roles, por ejemplo `["administrador", "cocina"]` |
| `iat`, `exp` | Emisión y vencimiento |
| `iss` | Emisor |

- Los permisos no viajan en el token: cada servidor los deduce de `roles`.
- **Duración:** el token de acceso dura `JWT_EXPIRES_MINUTES`. El de refresco dura `JWT_REFRESH_HOURS` y se invalida al cerrar sesión.
- **Verificación:** exigir `exp`, `iat`, `sub` e `iss`, y usar una lista blanca de algoritmos (`algorithms=["HS256"]`), nunca el `alg` que declara el token.
- **Errores:** token ausente, inválido o vencido, 401. Rol sin permiso, 403.
- **Google y GitHub:** Django recibe el código de OAuth, obtiene el correo verificado (en GitHub, con el permiso `user:email`) y busca la identidad. Si no existe pero el correo coincide, la vincula; si no, crea un usuario `cliente`. Luego redirige a React con un **código de un solo uso** que React canjea por el token, para que el token no aparezca en la dirección.
- **Teléfono:** es obligatorio. Tras entrar por primera vez con Google o GitHub se pide en un paso de completar perfil (HU-02).
- **Cada endpoint** declara qué roles acepta y, si corresponde, comprueba que el recurso sea del usuario.

## 7. Base de datos: qué se ingresa en cada tabla

PostgreSQL. Dinero en `numeric(10,2)`, en bolivianos.

| Tabla | Columnas | Qué se ingresa |
|---|---|---|
| `rol` | id, nombre (único) | Fijo: `cliente`, `cocina`, `finanzas`, `administrador` |
| `usuario` | id, nombre, apellido_paterno, apellido_materno (nulo), email (único), telefono, nit (nulo), password_hash (nulo), es_habitual, activo | Una fila por persona. `password_hash` queda vacío si solo entra con Google o GitHub. `es_habitual` y `nit` no se usan |
| `usuario_rol` | usuario_id, rol_id | Una fila por cada rol de una persona. Clave primaria compuesta |
| `identidad` | id, usuario_id, proveedor, id_proveedor | Una fila por cuenta de Google o GitHub vinculada. `proveedor` es `google` o `github` |
| `plato` | id, nombre, descripcion, precio, habilitado | Fijo: los 8 platos del menú, con descripción. `habilitado` es verdadero o falso |
| `disponibilidad_diaria` | id, plato_id, fecha, porciones_totales, porciones_reservadas | Una fila por plato y fecha. Cocina fija `porciones_totales`; cada pedido suma a `porciones_reservadas` |
| `pedido` | id, cliente_id, estado, creado_en, hora_recojo, hora_salida (nulo), modificaciones (nulo), metodo_pago, pagado | Un pedido por compra. `estado` inicia en `pendiente`. `metodo_pago` es `qr`. `pagado` es verdadero al confirmar |
| `detalle_pedido` | id, pedido_id, plato_id, cantidad, precio_unitario | Una fila por plato del pedido. `precio_unitario` copia el precio vigente al comprar |
| `auditoria` | id, usuario_id, pedido_id (nulo), accion, motivo (nulo), monto (nulo), fecha | Una fila por cambio de estado, apertura o cierre del local y reembolso. `accion`: `cambio_estado`, `abrir_local`, `cerrar_local`, `reembolso_total`, `reembolso_parcial`. En `cambio_estado`, `motivo` guarda `estado_anterior->estado_nuevo` (por ejemplo `pendiente->en_preparacion`) |
| `configuracion` | id, local_abierto, max_platos_pedido | Una sola fila (`id = 1`). Inicia con el local cerrado y máximo 10 platos. El administrador cambia el máximo; Cocina abre y cierra el local |
| `token_refresco` | jti (único), usuario_id, expira_en, revocado | Una fila por sesión iniciada (HU-01). Se marca `revocado` al cerrar sesión (HU-03). Solo la usa Django; Flask no puede leerla |
| `codigo_oauth` | codigo_hash (único), usuario_id, expira_en | Código de un solo uso (SHA-256) que React canjea tras entrar con Google o GitHub. Dura 60 segundos y se borra al canjearlo. Solo lo usa Django |

- **No hay columna `total`** ni en `pedido` ni en ninguna otra tabla: el total se calcula.
- **Datos de volumen:** `seed.py` genera 100 004 usuarios, 100 000 pedidos, unas 165 000 líneas de detalle y unas 308 000 filas de auditoría, en 3 años simulados (2023-12-16 a 2026-12-14). `disponibilidad_diaria` (8 760 filas) se deriva de los pedidos. `token_refresco` y `codigo_oauth` quedan vacías: las llena el sistema. La justificación por tabla está en `docs/decisiones/Decision_Generacion_De_Datos.md`.
- Los usuarios nuevos de Google o GitHub nacen con teléfono vacío (`''`); HU-02 lo pide.

## 8. Estados y transiciones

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

## 9. Cálculos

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

## 10. Permisos por rol

| Rol | Puede |
|---|---|
| `cliente` | Ver menú; armar el carrito; finalizar compra; ver solo sus pedidos y su cuenta |
| `cocina` | Ver pedidos y su detalle; cambiar estados; abrir y cerrar el local; habilitar platos; registrar porciones |
| `finanzas` | Historial general y última jornada (solo lectura, en Flask) |
| `administrador` | Todo lo de los otros roles, más usuarios y roles, menú y configuración, métricas, reembolsos y auditoría |

## 11. Reglas de negocio (completar al desarrollar)

`Dónde se valida`: archivo y función. `Respuesta de la API`: código HTTP y `code`. `Prueba`: archivo y nombre. Cada regla debe tener su comentario `RN-xx` (sección 5).

| RN | Regla | Dónde se valida | Respuesta de la API | Prueba |
|---|---|---|---|---|
| RN-01 | Un pedido solo admite modificaciones al crearlo | Carrito: un solo texto (`paginas/carrito/Carrito.jsx`). Servidor: se guardan solo en `POST /api/pedidos`; ningún endpoint las cambia (`api/reglas.py`, `MAX_CARACTERES_MODIFICACIONES`) | 400 `VAL-02` si pasan de 300 caracteres; 422 `RN-01` si cocina intenta cambiarlas | `tests/test_pedido.py::test_rn_01_las_modificaciones_se_guardan_al_crear_y_tienen_limite`, `tests/test_estado.py::test_rn_01_no_se_cambian_las_modificaciones_de_un_pedido_enviado` |
| RN-02 | El administrador define el máximo de platos por pedido | `configuracion`; se entrega en `GET /api/menu`. Rechazo: `api/reglas.py::exigir_maximo_de_platos` | `max_platos_pedido`; rechazo 422 `RN-02` | `tests/test_carrito.py::test_rn_02_el_menu_entrega_el_maximo_configurado`, `tests/test_pedido.py::test_rn_02_mas_platos_que_el_maximo_responde_422` |
| RN-03 | Solo cocina o administrador habilitan o deshabilitan platos | `api/reglas.py::ROLES_QUE_GESTIONAN_PLATOS`, que exigen las rutas de `rutas/plato_rutas.py` con `@requiere_sesion` | 403 `AUTH-06` a otros roles; 401 sin sesión | `tests/test_plato.py::test_rn_03_cocina_y_administrador_cambian_el_estado_de_un_plato`, `tests/test_plato.py::test_rn_03_otros_roles_reciben_403_y_sin_sesion_401` |
| RN-04 | Un plato deshabilitado no se puede pedir; lo ya confirmado continúa | `api/reglas.py::plato_se_puede_pedir` | En el menú: 200 con `se_puede_agregar: false`. Al comprar: 422 `RN-04` (`api/reglas.py::exigir_plato_pedible`) | `tests/test_menu.py::test_rn_04_un_plato_deshabilitado_no_se_puede_agregar`, `tests/test_pedido.py::test_rn_04_un_plato_deshabilitado_responde_422`, `tests/test_plato.py::test_rn_04_un_plato_deshabilitado_se_ve_en_el_menu_y_no_se_puede_pedir`, `tests/test_plato.py::test_rn_04_los_pedidos_ya_confirmados_continuan` |
| RN-05 | La hora de recojo es al menos 30 minutos después de crear el pedido | `api/reglas.py::hora_minima_recojo` | `hora_minima_recojo`; al comprar: 422 `RN-05` (`api/reglas.py::exigir_hora_de_recojo`) | `tests/test_carrito.py::test_rn_05_...`, `tests/test_pedido.py::test_rn_05_rechaza_recojo_antes_de_30_minutos` |
| RN-07 | No se cierra el local con pedidos `pendiente` o `en_preparacion` | `api/reglas.py::exigir_sin_pedidos_en_curso` | 422 `RN-07` con la cantidad | `tests/test_local.py::test_rn_07_no_se_cierra_con_pedidos_sin_terminar` |
| RN-08 | Al cerrar el local, los `preparado` pasan a `no_recogido` | `api/servicios/local_servicio.py::cerrar` (`ESTADO_AL_CERRAR` en reglas.py) | 200 con `no_recogidos` | `tests/test_local.py::test_rn_08_al_cerrar_los_preparados_pasan_a_no_recogido` |
| RN-09 | Al abrir el local, los platos deshabilitados siguen así hasta confirmarlo | `api/reglas.py::platos_a_habilitar` | 200 con `habilitados` | `tests/test_local.py::test_rn_09_los_deshabilitados_siguen_asi_si_no_se_confirman` |
| RN-10 | Un `recogido` no se modifica; reembolso total pasa a `reembolsado`, parcial lo deja `recogido` | `api/reglas.py::exigir_pedido_modificable` (reembolsos: pendiente, HU-19) | 422 `RN-10` | `tests/test_estado.py::test_rn_10_un_pedido_recogido_no_se_modifica` |
| RN-11 | Solo el administrador reembolsa `preparado`, `recogido` o `no_recogido`, con motivo y monto | | | |
| RN-13 | No se aceptan pedidos con el local cerrado | `api/reglas.py::local_acepta_pedidos` | En el menú: 200 con `local_abierto: false`. Al comprar: 422 `RN-13` (`api/reglas.py::exigir_local_abierto`) | `tests/test_menu.py::test_rn_13_con_el_local_cerrado_no_se_puede_agregar_nada`, `tests/test_pedido.py::test_rn_13_con_el_local_cerrado_responde_422` |
| RN-14 | No se piden más porciones que las disponibles del día | `api/repositorios/pedido_repositorio.py::reservar_porciones` (UPDATE atómico) y `api/reglas.py::exigir_porciones` | 422 `RN-14`; no queda nada reservado | `tests/test_pedido.py::test_rn_14_sin_porciones_suficientes_responde_422_y_no_reserva_nada` |
| RN-15 | Las porciones del día solo se cambian con el local cerrado | `api/reglas.py::exigir_local_cerrado_para_porciones` | 422 `RN-15` | `tests/test_porcion.py::test_rn_15_con_el_local_abierto_responde_422` |
| RN-16 | Advertencia si hay más de 6 platos en preparación, sin bloquear | `api/reglas.py::advertencia_de_cocina` | 200 con `advertencia` | `tests/test_estado.py::test_rn_16_avisa_sin_bloquear_cuando_se_pasa_de_6_platos` |

Reglas descartadas, que no se implementan: RN-06, RN-12 y RN-17.

## 12. Historias y trazabilidad

Orden de desarrollo: HU-00 a HU-05 (terminadas; HU-04 y HU-05 se adelantaron), HU-06, HU-16, HU-17, HU-11, HU-12, HU-10, HU-08 (adelantada: se hizo después de HU-07), HU-09, HU-07 (adelantada: se hizo justo después de HU-06), HU-19, HU-13, HU-14, HU-18, HU-20, HU-15, y el despliegue. Flask se crea con la primera HU que lo necesita (HU-13).

Completa `Issue`, `Endpoint` y `Prueba` al terminar cada HU. Es la tabla de trazabilidad del informe.

| HU | Entrevista de origen | Regla o rol | Issue | Endpoint | Prueba |
|---|---|---|---|---|---|
| HU-00 (técnica) | Relacionada con E1: P7, P8, P9, P12, P13 y P14; E2: P2 y P8; E3: P3 y P7 | todos | (pendiente) | no aplica | `db/seed/seed.py` (verifica coherencia al terminar) |
| HU-01 | Relacionada con E1: P11; E3: P2 | todos | (pendiente) | `POST /api/auth/login`, `POST /api/auth/refresh`, `POST /api/auth/canjear-codigo`, `GET /api/auth/oauth/<proveedor>/login`, `GET /api/auth/oauth/<proveedor>/callback` | `backend_django/api/tests/` (test_login, test_oauth, test_refresco, test_tokens) |
| HU-02 | Relacionada con E1: P2 y P11; E3: P2 y P10 | cliente | (pendiente) | `POST /api/auth/registro`, `PATCH /api/cuenta/perfil` | `backend_django/api/tests/` (test_registro, test_perfil) |
| HU-03 | Relacionada con E3: P2 y P10 | todos | (pendiente) | `GET /api/cuenta`, `POST /api/auth/logout` | `backend_django/api/tests/test_sesion.py` |
| HU-04 | E1: P2, P4 y P11; E2: P6 y P9 | cliente, RN-04, RN-13 | (pendiente) | `GET /api/menu` | `backend_django/api/tests/test_menu.py` |
| HU-05 | E1: P2; E2: P7; E3: P8 | cliente, RN-01, RN-05 | (pendiente) | `GET /api/menu` (campos nuevos) | `backend_django/api/tests/test_carrito.py` |
| HU-06 | E1: P4, P5, P8 y P9; E2: P2, P8 y P10; E3: P8 y P9 | cliente, RN-02, 04, 05, 13, 14 | (pendiente) | `POST /api/pedidos` | `backend_django/api/tests/test_pedido.py` |
| HU-07 | Relacionada con E1: P11; E3: P2 | cliente | (pendiente) | `GET /api/mis-pedidos`, `GET /api/mis-pedidos/<id>` | `backend_django/api/tests/test_historial.py` |
| HU-08 | E1: P3; E2: P1 y P3; E3: P1 y P2 | cocina | (pendiente) | `GET /api/cocina/pedidos`, `GET /api/cocina/pedidos/<id>` | `backend_django/api/tests/test_cocina.py` |
| HU-09 | E2: P1, P3 y P5; E3: P1 y P2 | cocina, RN-01, 10, 16 | (pendiente) | `PATCH /api/cocina/pedidos/<id>/estado` | `backend_django/api/tests/test_estado.py` |
| HU-10 | E1: P4 y P8; E3: P5 | cocina, RN-07, 08, 09, 13 | (pendiente) | `GET /api/cocina/local`, `POST /api/cocina/local/abrir`, `POST /api/cocina/local/cerrar` | `backend_django/api/tests/test_local.py` |
| HU-11 | E2: P6 y P9 | cocina, RN-03, RN-04 | (pendiente) | `GET /api/cocina/platos`, `PATCH /api/cocina/platos/<id>` | `backend_django/api/tests/test_plato.py` |
| HU-12 | Relacionada con E1: P7; E2: P2, P6 y P8 | cocina, RN-14, RN-15 | (pendiente) | `GET /api/cocina/porciones`, `PATCH /api/cocina/porciones/<id>` | `backend_django/api/tests/test_porcion.py` |
| HU-13 | Relacionada con E1: P8 y P13 | finanzas | (pendiente) | `GET /api/finanzas/pedidos` (Flask) | `backend_flask/tests/test_historial.py` |
| HU-14 | E1: P8 y P13 | finanzas | | | |
| HU-15 | Relacionada con E1: P2, P8 y P9 | administrador | | | |
| HU-16 | Relacionada con E1: P9 | administrador | | | |
| HU-17 | E1: P9; relacionada con P12 | administrador, RN-02 | | | |
| HU-18 | E1: P13 | administrador | (pendiente) | `GET /api/finanzas/metricas` (Flask) | `backend_flask/tests/test_metricas.py` |
| HU-19 | E1: P6 y P14; E3: P4 y P7 | administrador, RN-10, RN-11 | | | |
| HU-20 | E1: P14; E3: P4 y P7 | administrador | | | |

## 13. Estado actual y avisos

**Terminado:** documentación (reglas, historias, diagramas, decisiones), HU-00 (base de datos, datos de volumen y Docker), HU-01 (ingreso), HU-02 (registro y completar perfil), HU-03 (mi cuenta y cierre de sesión), HU-04 (menú), HU-05 (carrito), HU-06 (finalizar la compra) y HU-07 (historial de compras); las 93 pruebas de Django pasan. **En curso:** HU-08 (pedidos en cocina): código escrito, falta ejecutar `test_cocina.py` en Docker y probarla en el navegador como cocina y como cliente (403). HU-09 (cambiar estado): código escrito, falta probarla en Docker. HU-10 (abrir y cerrar el local): código escrito, falta probarla en Docker. HU-11 (habilitar y deshabilitar platos): código escrito, falta ejecutar `test_plato.py` y probarla en el navegador como cocina y como cliente (403). HU-12 (porciones del día): código escrito, falta ejecutar `test_porcion.py` en Docker y probarla en el navegador como cocina y como cliente (403). HU-13 (historial general, primera HU de Flask): código escrito y probado en un PostgreSQL 16 local con 96 000 pedidos; falta levantar todo con `docker compose up -d --build` y probarla en el navegador como finanzas, administrador y cliente (403). HU-18 (métricas, Flask): código escrito; falta ejecutar `test_metricas.py` contra el PostgreSQL de Docker y probarla en el navegador como administrador y como finanzas y cliente (403). **Sigue:** HU-16 y HU-17.

**Avisos conocidos**

- **Pruebas de Flask.** Corren contra el PostgreSQL de Docker con el seed cargado y solo leen: comparan la API con consultas SQL independientes (por ejemplo, el filtro por día contra `AT TIME ZONE 'America/La_Paz'`). Si la base está vacía, las que necesitan datos se omiten.
- **Pruebas con SQLite.** Las pruebas de Django corren con SQLite, que no se comporta igual que PostgreSQL. Desde HU-06 (reserva atómica de porciones) y en las HU de Flask (zona horaria, agregaciones), las pruebas de esa lógica deben correr contra el PostgreSQL de Docker.
- **Documentación por actualizar:** el diagrama y `Base_de_Datos.md` deben incluir `token_refresco` y `codigo_oauth`; `Decision_Generacion_De_Datos.md` debe decir que esas dos tablas quedan vacías en el seed; el seed incluye el usuario `finanzas@elcortijo.test`.
- **Token de refresco** en `sessionStorage` (el de acceso, en memoria). Es una decisión de simplicidad: dejarla escrita en `Decision_Autenticacion.md` como alternativa descartada la cookie `HttpOnly`.
- Las filas vencidas de `token_refresco` no se purgan.
- **Perfil incompleto:** las HU de pedidos (HU-04 a HU-07) deben llamar a `cuenta_servicio.exigir_perfil_completo(request.usuario_id)` en su servicio; sin eso, un cliente sin teléfono podría pedir llamando a la API directamente. Las rutas con sesión usan `@requiere_sesion(roles=[...])` de `comun/autenticacion.py`.
- **Mensajes con acento:** los mensajes de error de HU-01 están sin acentos y los de HU-02 con acentos. Conviene unificarlos (cambio de texto en `errores.py`).
- El frontend se verificó con `npm run build` y pruebas temporales; no hay pruebas guardadas en el repositorio.
- El ingreso con Google y GitHub depende de las claves de la sección 2. Su prueba con un navegador real debe hacerse al levantar el sistema.

**Antes de subir a AWS**

- Instancia de al menos 2 GB de memoria (el seed usa unos 385 MB y la compilación de React también necesita memoria).
- `WEB_PORT=80`; grupo de seguridad con solo los puertos 22, 80 y 443.
- En `db`, quitar `ports` o limitarlo a `127.0.0.1:` para que la base no sea visible desde internet.
- `.env` del servidor con claves nuevas (base, `DJANGO_SECRET_KEY`, `JWT_SECRET_KEY`), `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS` con el dominio, `BACKEND_PUBLIC_URL` y `FRONTEND_URL` con `https://` y el dominio.
- HTTPS (Let's Encrypt) y subdominios; después, aplicaciones OAuth de producción (una aplicación de GitHub nueva y la dirección nueva en Google).

## 14. Registro de avance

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
- Reglas implementadas: RN-xx en archivo:funcion
- Pruebas: archivo y nombres de las pruebas
- Decisiones o supuestos:
```

### HU-00: Base de datos, datos de volumen y Docker
- Estado: terminada
- Rama y PR: feat/hu-00-base-de-datos, #(pendiente)
- Archivos creados o cambiados:
  - docker-compose.yml: servicios db, seed, backend_django y frontend; volumen `pgdata`
  - .env.example, .gitignore, .gitattributes (los `.sh`, `.sql` y `.py` con fin de línea LF)
  - db/init/01-roles.sh: crea los usuarios de Django y de Flask; 02-schema.sql: tablas, claves, restricciones e índices; 03-catalogo.sql: roles, 8 platos con descripción y configuración; 04-permisos.sh: Django lee y escribe, Flask solo lee
  - db/seed/seed.py, Dockerfile, requirements.txt: carga reproducible (semilla 42)
  - frontend/Dockerfile, nginx.conf, .dockerignore; backend_django/.dockerignore
  - docs/decisiones/Decision_Generacion_De_Datos.md
- Funciones: `seed.py` main(): vacía las tablas de volumen, genera usuarios, pedidos con detalle, auditoría y disponibilidad diaria (derivada), y verifica la coherencia; `hash_django()`: clave en formato pbkdf2_sha256 de Django
- Pruebas: la verificación al final de `seed.py` (porciones reservadas iguales a lo pedido; ningún pedido sin detalle). Probado en PostgreSQL 16: permisos de Flask y de Django, y que el seed se puede repetir
- Decisiones o supuestos (no vienen de entrevistas):
  - El healthcheck de `db` usa `pg_isready -h 127.0.0.1`: sin eso la base se marca lista antes de terminar de crear las tablas
  - El seed corre en cada `up` pero no hace nada si ya hay pedidos; `SEED_FORZAR=1` lo obliga
  - Simulación: 3 años, unos 91 pedidos al día, 90 % recogidos, 6 % no recogidos, 4 % reembolsados, 2 % de reembolsos parciales entre los recogidos; máximo inicial de 10 platos por pedido
  - Usuarios de prueba con nombres de las personas entrevistadas (solo nombres) y correos `@elcortijo.test`; el de finanzas es de prueba

### HU-01: Ingresar al sistema
- Estado: terminada
- Rama y PR: feat/hu-01-ingreso, #(pendiente)
- Archivos creados o cambiados:
  - db/init/02-schema.sql: se agregan las tablas token_refresco y codigo_oauth y un índice
  - db/init/04-permisos.sh: Flask no puede leer token_refresco ni codigo_oauth
  - db/seed/seed.py: el TRUNCATE incluye las dos tablas nuevas (sin ellas falla por las llaves foráneas)
  - docker-compose.yml: servicio backend_django; .env.example: variables de JWT, OAuth y Django
  - backend_django/config/: settings.py, urls.py, wsgi.py, settings_test.py y test_runner.py (pruebas con SQLite; crean las tablas desde los modelos)
  - backend_django/api/models/usuario.py: Rol, Usuario, UsuarioRol, Identidad; sesion.py: TokenRefresco, CodigoOAuth (todos managed=False, sin migraciones)
  - backend_django/api/comun/errores.py: ApiError y mensajes AUTH-01 a AUTH-04; http.py: metodo_y_errores, leer_json, texto_obligatorio; tokens.py: firma y verificación JWT HS256
  - backend_django/api/integraciones/oauth_cliente.py: cliente de Google y GitHub
  - backend_django/api/repositorios/usuario_repositorio.py y login_repositorio.py
  - backend_django/api/servicios/login_servicio.py y oauth_servicio.py
  - backend_django/api/rutas/login_rutas.py y oauth_rutas.py (rutas/__init__.py las descubre)
  - backend_django/api/tests/: base.py, test_login.py, test_oauth.py, test_refresco.py, test_tokens.py
  - frontend/src/repositorios/clienteHttp.js y loginRepositorio.js
  - frontend/src/servicios/loginServicio.js; contextos/SesionContexto.jsx; utilidades/validaciones.js; configuracion/vistasPorRol.js
  - frontend/src/componentes/: Pagina, Tarjeta, Aviso, Boton, Campo, Encabezado
  - frontend/src/paginas/login/Ingreso.jsx y RetornoOauth.jsx; paginas/inicio/Inicio.jsx
  - frontend/src/rutas/: AppRutas.jsx, RutaProtegida.jsx, modulos/loginRutas.jsx, modulos/inicioRutas.jsx
  - frontend/src/estilos/: index.css, base/ (variables, reset), componentes/ (pagina, tarjeta, formulario, boton, aviso, encabezado), paginas/ (login, inicio)
- Funciones y endpoints:
  - login_servicio.py: login_con_clave(), emitir_sesion(), renovar_acceso(), canjear_codigo()
  - oauth_servicio.py: iniciar_oauth(), completar_oauth()
  - tokens.py: crear_acceso(), crear_refresco(), verificar_acceso(), verificar_refresco()
  - login_repositorio.py: revocar_refresco() (lo usa HU-03 al cerrar sesión)
  - POST /api/auth/login: público; {email, password}; 200 con access_token, refresh_token, usuario; 400 formato; 401 AUTH-01
  - POST /api/auth/refresh: público; {refresh_token}; 200 con nuevo access_token; 401 AUTH-02
  - GET /api/auth/oauth/<google|github>/login: redirige al proveedor con state firmado; 404 si el proveedor no existe
  - GET /api/auth/oauth/<proveedor>/callback: redirige a React con ?codigo=... o ?error=AUTH-xx; nunca pone el token en la dirección
  - POST /api/auth/canjear-codigo: público; {codigo}; 200 igual que login; 401 AUTH-03
  - Frontend: loginServicio.js (ingresarConClave, ingresarConCodigo, renovarSesion, olvidarSesion); rutas /ingreso, /auth/callback y / (protegida)
- Reglas implementadas: ninguna (HU-01 no tiene reglas RN)
- Pruebas: backend_django/api/tests/ (28 pruebas); se ejecutan con `python manage.py test --settings=config.settings_test`. Además se probó a mano en PostgreSQL 16 con el seed: ingreso del personal y de clientes, vinculación por correo, usuario nuevo, código de un solo uso y permisos de Flask. El frontend se verificó con `npm run build` y con 7 pruebas temporales en jsdom (validación antes de enviar, vistas según el rol, error del servidor conservando lo escrito, recuperar sesión al recargar, refresco vencido, canje único del código de OAuth y error de OAuth); esas pruebas no se guardaron en el repositorio. No se ha probado en un navegador real
- Decisiones o supuestos (no vienen de entrevistas):
  - El esquema no tenía dónde guardar sesiones de refresco ni códigos de un solo uso, y DJANGO_DB_USER no puede crear tablas: se agregan token_refresco y codigo_oauth en 02-schema.sql
  - El código de OAuth se guarda como hash y dura 60 segundos; Flask no puede leer estas dos tablas
  - Refresco: dura JWT_REFRESH_HOURS (12 por defecto); la invalidación al cerrar sesión se conecta en HU-03. Las filas vencidas no se purgan
  - Token de acceso en memoria y de refresco en sessionStorage: recargar la página conserva la sesión, cerrar la pestaña no
  - Usuario nuevo por Google o GitHub: teléfono vacío ('') y apellido paterno vacío si el proveedor no lo da; "perfil_completo" lo indica y HU-02 pide el teléfono
  - Correo de OAuth no verificado: se rechaza y no se crea nada
  - Credenciales incorrectas, correo inexistente, usuario inactivo y usuario sin clave dan el mismo 401 AUTH-01
  - Las claves se verifican con los hashers de Django; seed.py genera pbkdf2_sha256 compatible
  - Frontend: React con Vite, JavaScript, react-router-dom y CSS plano con BEM; sin otras librerías. En desarrollo fuera de Docker, Vite reenvía /api a Django; dentro de Docker lo hace nginx
  - RutaProtegida admite `roles` para las vistas por rol de las HU siguientes; la autorización real sigue en cada endpoint

### HU-02: Registrarse como cliente
- Estado: terminada
- Rama y PR: feat/hu-02-registro, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/comun/autenticacion.py (nuevo): decorador `requiere_sesion(roles)`
  - backend_django/api/comun/validaciones.py (nuevo): formato de registro y de perfil
  - backend_django/api/comun/perfil.py (nuevo): `perfil_completo()` y `datos_usuario()`
  - backend_django/api/comun/errores.py (cambiado): + SESION_INVALIDA (AUTH-05), SIN_PERMISO (AUTH-06), CORREO_REPETIDO (REG-01), PERFIL_INCOMPLETO (PERFIL-01)
  - backend_django/api/servicios/login_servicio.py (cambiado): usa `datos_usuario()` de comun/perfil.py; el usuario de la sesión ahora incluye `apellido_paterno`
  - backend_django/api/repositorios/cuenta_repositorio.py, servicios/cuenta_servicio.py, rutas/cuenta_rutas.py (nuevos)
  - backend_django/api/tests/test_registro.py y test_perfil.py (nuevos)
  - frontend/src/repositorios/cuentaRepositorio.js, servicios/cuentaServicio.js, utilidades/validacionesCuenta.js (nuevos)
  - frontend/src/paginas/registro/Registro.jsx y CompletarPerfil.jsx; rutas/modulos/registroRutas.jsx (nuevos)
  - frontend/src/servicios/loginServicio.js (cambiado): `aSesion` se exporta; contextos/SesionContexto.jsx (cambiado): + `registrar` y `actualizarUsuario`; rutas/RutaProtegida.jsx (cambiado): lleva a /completar-perfil al cliente sin teléfono; paginas/login/Ingreso.jsx (cambiado): enlace "Crear cuenta"
- Funciones y endpoints:
  - cuenta_servicio.py: registrar_cliente(), completar_perfil(), exigir_perfil_completo()
  - POST /api/auth/registro: público; {nombre, apellido_paterno, apellido_materno?, email, telefono, nit?, password}; 201 con la misma sesión que el login; 400 VAL-02 formato; 409 REG-01 correo repetido. El rol siempre es `cliente`: el cuerpo no puede traer roles ni otros campos
  - PATCH /api/cuenta/perfil: rol cliente; {telefono, apellido_paterno?}; 200 con {usuario}; 400 VAL-02; 401 AUTH-05; 403 AUTH-06. Solo modifica la cuenta del token
  - Frontend: rutas /registro (pública) y /completar-perfil (protegida, rol cliente)
- Pruebas: backend_django/api/tests/test_registro.py (9) y test_perfil.py (10); en total 47 pruebas en la suite. Además se probó a mano en PostgreSQL 16 con el seed (registro, correo repetido sin distinguir mayúsculas, ingreso con Google sin apellido, completar perfil, personal de cocina con 403). El frontend se verificó con `npm run build` y 11 pruebas temporales en jsdom (no guardadas)
- Decisiones o supuestos (no vienen de entrevistas):
  - Tras registrarse, el cliente queda con la sesión iniciada
  - Contraseña: mínimo 8 caracteres, sin más reglas
  - Teléfono: 8 dígitos que empiezan con 6 o 7; se guarda sin espacios ni guiones
  - Perfil completo = teléfono y apellido paterno. Quien entra por Google o GitHub sin apellido lo completa junto con el teléfono
  - El correo se guarda en minúsculas y no distingue mayúsculas al buscar; repetido responde 409 REG-01 (no es una regla RN-xx)
  - Un solo apellido materno y NIT opcionales; no se usan en el sistema
  - El bloqueo por perfil incompleto vive en el servidor (`exigir_perfil_completo`) y en la ruta del frontend; el personal (cocina, finanzas) no es redirigido a completar perfil
  - Sin cambio de esquema ni de permisos de base de datos

### HU-03: Ver mi cuenta y cerrar sesión
- Estado: terminada
- Rama y PR: feat/hu-03-cuenta, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/servicios/sesion_servicio.py y rutas/sesion_rutas.py (nuevos); tests/test_sesion.py (nuevo)
  - frontend/src/repositorios/sesionRepositorio.js, servicios/sesionServicio.js, paginas/cuenta/MiCuenta.jsx, rutas/modulos/cuentaRutas.jsx, estilos/paginas/cuenta.css (nuevos)
  - frontend/src/componentes/Encabezado.jsx y estilos/componentes/encabezado.css (cambiados: enlace a Mi cuenta y botón de cerrar sesión); estilos/index.css (+1 @import)
- Funciones y endpoints:
  - sesion_servicio.py: ver_cuenta(), cerrar_sesion()
  - GET /api/cuenta: cualquier rol; 200 con {usuario}; 401 AUTH-05
  - POST /api/auth/logout: público; {refresh_token}; 200; 400 VAL-02; 401 AUTH-02; repetirlo no es error
- Reglas implementadas: ninguna
- Pruebas: test_sesion.py (7)
- Decisiones o supuestos (no vienen de entrevistas):
  - Excepción a "no editar existentes": la barra superior es un componente compartido
  - Cerrar sesión borra sessionStorage y recarga en /ingreso: así se descartan token, estado y caché en memoria. Las HU siguientes no deben guardar datos del usuario en localStorage
  - Se cierra solo la sesión actual, no las de otros dispositivos
  - El token de acceso ya emitido sigue siendo válido hasta vencer (JWT sin estado); se revoca el de refresco
  - Si no hay conexión al cerrar sesión, se borra en el navegador y el refresco queda sin revocar hasta vencer

### HU-04: Ver el menú
- Estado: terminada
- Rama y PR: feat/hu-04-menu, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/: models/menu.py (+1 línea en models/__init__.py), reglas.py, repositorios/menu_repositorio.py, servicios/menu_servicio.py, rutas/menu_rutas.py, tests/test_menu.py (nuevos)
  - frontend/src/: repositorios/menuRepositorio.js, servicios/menuServicio.js, paginas/menu/Menu.jsx, rutas/modulos/menuRutas.jsx, estilos/paginas/menu.css (nuevos)
  - frontend/src/: configuracion/vistasPorRol.js, paginas/inicio/Inicio.jsx, estilos/paginas/inicio.css (cambiados: la vista Menú es un enlace); estilos/index.css (+1 @import)
- Funciones y endpoints:
  - menu_servicio.py: ver_menu(), hoy() (fecha en America/La_Paz)
  - GET /api/menu: rol cliente; `nombre`, `ordering` (nombre, -nombre, precio, -precio), `page`, `page_size` (máx. 50); 200 con local_abierto, fecha, results, count, page, page_size; 400 VAL-02; 401; 403 AUTH-06 o PERFIL-01
- Reglas implementadas: RN-04 y RN-13 en api/reglas.py (solo informan; el rechazo 422 es de HU-06)
- Pruebas: test_menu.py (8)
- Decisiones o supuestos (no vienen de entrevistas):
  - El menú se vuelve a pedir cada 5 segundos (CC-5), sin WebSockets
  - Con el local cerrado no se muestran las porciones
  - Un plato sin fila de disponibilidad hoy se muestra como agotado
  - El botón para agregar al carrito se crea en HU-05 y usa `se_puede_agregar`

### HU-05: Armar el carrito
- Estado: terminada
- Rama y PR: feat/hu-05-carrito, #(pendiente)
- Archivos creados o cambiados:
  - frontend/src/: repositorios/carritoRepositorio.js, servicios/carritoServicio.js, contextos/useCarrito.js, componentes/Cantidad.jsx, componentes/EstadoLocal.jsx, paginas/carrito/Carrito.jsx, rutas/modulos/carritoRutas.jsx, estilos/paginas/carrito.css, estilos/componentes/cantidad.css, estilos/componentes/estadoLocal.css (nuevos)
  - Cambiados: paginas/menu/Menu.jsx, servicios/menuServicio.js (verMenuCompleto), configuracion/vistasPorRol.js, estilos/index.css, estilos/paginas/menu.css, estilos/base/variables.css (+`--color-exito`)
  - backend_django/api/: reglas.py, repositorios/menu_repositorio.py, servicios/menu_servicio.py (cambiados); tests/test_carrito.py (nuevo)
- Funciones y endpoints:
  - reglas.hora_minima_recojo(); menu_servicio.hora_minima_de_hoy()
  - GET /api/menu agrega max_platos_pedido y hora_minima_recojo ("HH:MM" en La Paz o null)
- Reglas: RN-05 (hora mínima), RN-02 (máximo) y RN-13 (local cerrado) se avisan; el rechazo de RN-01, 02, 04, 05, 13 y 14 es de HU-06
- Pruebas: test_carrito.py (3)
- Decisiones o supuestos (no vienen de entrevistas):
  - El carrito se guarda en sessionStorage por usuario; se borra al cerrar sesión
  - El recojo es el mismo día
  - Modificaciones: máximo 300 caracteres
  - El botón + se bloquea al llegar a las porciones disponibles o al máximo por pedido; si la disponibilidad baja después, se avisa
  - El estado del local (abierto o cerrado) se muestra en el menú y en el carrito con `EstadoLocal`, a partir de `local_abierto` de `GET /api/menu`; no hay endpoint nuevo. No se muestra nada hasta la primera respuesta del servidor, para no mostrar un "cerrado" falso. Reemplaza los avisos de local cerrado que había en `Menu.jsx` y `Carrito.jsx`

### HU-06: Finalizar la compra
- Estado: terminada
- Rama y PR: feat/hu-06-compra, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/: models/pedido.py (+1 línea en models/__init__.py), repositorios/pedido_repositorio.py, servicios/pedido_servicio.py, rutas/pedido_rutas.py, tests/test_pedido.py (nuevos); reglas.py (funciones `exigir_*`) y comun/errores.py (`PLATO_INEXISTENTE`) (cambiados)
  - frontend/src/: repositorios/pedidoRepositorio.js, servicios/pedidoServicio.js, paginas/pedido/PedidoConfirmado.jsx, rutas/modulos/pedidoRutas.jsx, estilos/paginas/pedido.css (+1 @import) (nuevos); paginas/carrito/Carrito.jsx (cambiado: botón "Confirmar y pagar"), contextos/useCarrito.js (cambiado: `vaciar()`)
- Funciones y endpoints:
  - pedido_servicio.crear_pedido(): una transacción que valida las reglas, crea el pedido y sus líneas y reserva las porciones
  - POST /api/pedidos: rol cliente; cuerpo `{platos: [{plato_id, cantidad}], modificaciones, hora_recojo: "HH:MM"}`; 201 con id, estado, pagado, hora_recojo, modificaciones, total y platos; 400 VAL-02; 401; 403 AUTH-06 o PERFIL-01; 404 PED-01; 422 con `code` RN-13, RN-04, RN-02, RN-05 o RN-14 (en ese orden)
- Reglas implementadas: RN-01, RN-02, RN-04, RN-05, RN-13 y RN-14 en api/reglas.py
- Pruebas: test_pedido.py (13)
- Decisiones o supuestos (no vienen de entrevistas):
  - El pedido nace `pendiente` y `pagado = true`; el pago QR es simulado: se acepta siempre
  - La reserva de porciones es un UPDATE atómico por plato (sección 9) dentro de `transaction.atomic()`: si un plato falla, se deshace todo. Las pruebas corren con SQLite; la reserva debe comprobarse también contra PostgreSQL (aviso de la sección 13)
  - La hora de recojo llega como "HH:MM" de hoy en La Paz; el servidor arma la fecha. Debe ser 30 minutos o más después del momento de la compra, medido con segundos
  - El total se calcula al responder y no se guarda; cada línea guarda el `precio_unitario` vigente
  - Con éxito, React vacía el carrito y va a una pantalla provisional `/pedido-confirmado`. Cuando exista HU-07 (historial), ir allí. Si el servidor rechaza la compra, el carrito queda igual y se muestra el mensaje
  - El carrito se vacía con `vaciar()` de `useCarrito`, que guarda en `sessionStorage` en el acto. Cambiar solo el estado no basta: al navegar, la página se desmonta antes de que el efecto guarde y el carrito vuelve a leerse lleno. Excepción a "no editar existentes"
  - `POST /api/pedidos` usa la ruta `pedidos`; HU-07 debe agregar el GET en esa misma ruta (despachando por método) o usar otra
  - Un plato que no existe responde 404 `PED-01`; el máximo de 50 platos distintos y de 1000 unidades por línea es solo un límite de formato

### HU-07: Ver mi historial de compras
- Estado: terminada
- Rama y PR: feat/hu-07-historial, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/: repositorios/historial_repositorio.py, servicios/historial_servicio.py, rutas/historial_rutas.py, tests/test_historial.py (nuevos); comun/errores.py (cambiado: +`PEDIDO_AJENO` y `PEDIDO_INEXISTENTE`)
  - frontend/src/: repositorios/historialRepositorio.js, servicios/historialServicio.js, paginas/historial/MisPedidos.jsx, rutas/modulos/historialRutas.jsx, configuracion/estadosPedido.js, utilidades/formatoPedido.js, estilos/paginas/historial.css (nuevos)
  - Cambiados: estilos/index.css (+1 @import), configuracion/vistasPorRol.js ("Mis pedidos" es un enlace), paginas/carrito/Carrito.jsx (al comprar va a `/mis-pedidos`)
- Funciones y endpoints:
  - historial_servicio.listar_mis_pedidos(): pedidos del usuario autenticado, con sus platos, modificaciones, hora de recojo y total calculado
  - historial_servicio.ver_pedido(): un pedido; 403 si es de otro cliente
  - GET /api/mis-pedidos: rol cliente; `estado`, `ordering` (-creado_en, creado_en), `page`, `page_size` (máx. 50); 200 con results, count, page, page_size; cada pedido trae id, estado, pagado, creado_en, fecha_recojo, hora_recojo, modificaciones, total y platos; 400 VAL-02; 401; 403 AUTH-06 o PERFIL-01
  - GET /api/mis-pedidos/<id>: rol cliente; 200 con el mismo formato; 401; 403 `PED-02` si el pedido es de otro cliente, o AUTH-06 / PERFIL-01; 404 `PED-03`
- Reglas implementadas: ninguna RN (la HU no tiene reglas de negocio); el acceso por propiedad se resuelve en `historial_servicio.ver_pedido()`
- Pruebas: test_historial.py (15)
- Decisiones o supuestos (no vienen de entrevistas):
  - Se usó la ruta `mis-pedidos` en archivos nuevos, en lugar de agregar el GET a `pedidos`: así no se edita `pedido_rutas.py` y `test_solo_acepta_post` de HU-06 sigue valiendo
  - El historial se vuelve a pedir cada 5 segundos para que el estado cambie sin recargar (igual que el menú, sin WebSockets)
  - Las fechas se entregan en hora de La Paz: `creado_en` con desplazamiento (-04:00), `fecha_recojo` (YYYY-MM-DD) y `hora_recojo` (HH:MM). React solo recorta el texto
  - Más recientes primero por defecto; filtro opcional por estado; 10 pedidos por página
  - Consultar un pedido que no existe responde 404 `PED-03` y uno ajeno 403 `PED-02`; esa diferencia permite saber que el id existe, pero es lo que pide la historia
  - El detalle `GET /api/mis-pedidos/<id>` existe por el criterio de 403, pero React no lo usa: la lista ya trae todo
  - `paginas/pedido/PedidoConfirmado.jsx` y su ruta quedaron sin uso (el carrito ya no navega allí); se pueden borrar en un commit aparte
  - Desde el carrito se llega con `state.pedidoNuevo`, que muestra un aviso de confirmación en el historial

### HU-08: Ver los pedidos en cocina
- Estado: implementada; falta ejecutar `test_cocina.py` en Docker y probarla como cocina y como cliente (403)
- Rama y PR: feat/hu-08-cocina, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/: comun/pedidos.py, repositorios/cocina_repositorio.py, servicios/cocina_servicio.py, rutas/cocina_rutas.py, tests/test_cocina.py (nuevos)
  - frontend/src/: repositorios/cocinaRepositorio.js, servicios/cocinaServicio.js, configuracion/columnasCocina.js, paginas/cocina/PedidosCocina.jsx, paginas/cocina/DetallePedido.jsx, rutas/modulos/cocinaRutas.jsx, estilos/paginas/cocina.css (nuevos)
  - Cambiados: configuracion/vistasPorRol.js ("Pedidos" de cocina es un enlace), estilos/index.css (+1 @import)
- Funciones y endpoints:
  - cocina_servicio.ver_tablero(): las cuatro columnas con `count` (total real) y `results` (los que se muestran)
  - cocina_servicio.ver_pedido(): detalle con cliente, teléfono, platos, modificaciones, total y estado
  - comun/pedidos.py: total_de(), unidades_de(), linea_a_diccionario() (cálculos que comparten las vistas de cocina; el total no se guarda)
  - GET /api/cocina/pedidos: rol cocina (el administrador también lo tiene); 200 con `fecha` (la jornada), `local_abierto` y `columnas`: lista de { id (pendiente, en_preparacion, preparado, finalizados), count, results }; solo pedidos de la jornada de hoy; cada tarjeta trae id, estado, cliente, fecha_recojo, hora_recojo, unidades, total y con_modificaciones; 401; 403 AUTH-06
  - GET /api/cocina/pedidos/<id>: rol cocina; 200 con id, estado, pagado, creado_en, fecha_recojo, hora_recojo, modificaciones, total, platos y cliente { nombre, telefono }; 401; 403 AUTH-06; 404 `PED-03`
- Reglas implementadas: ninguna RN (la HU no tiene reglas de negocio)
- Pruebas: test_cocina.py (15)
- Decisiones o supuestos (no vienen de entrevistas):
  - El tablero muestra solo los pedidos de la jornada de hoy (día calendario en La Paz según `creado_en`, sección 9), es decir, los hechos mientras el local atiende. Sin ese filtro, Finalizados traería los 96 000 pedidos del seed. Si un pedido quedara pendiente de un día anterior no se vería (RN-07 impide cerrar el local con pedidos `pendiente` o `en_preparacion`, así que no debería ocurrir). La respuesta trae `fecha` y `local_abierto`, y la pantalla muestra el estado del local
  - Aun dentro de la jornada, cada columna muestra un máximo: 50 en los activos (por hora de recojo, el que vence primero) y 20 en Finalizados (los más recientes). El `count` entrega el total real; la pantalla avisa "Mostrando N de M". Los límites son `LIMITE_ACTIVOS` y `LIMITE_FINALIZADOS` en `cocina_servicio.py`
  - Tablero fijo: cuatro columnas en una fila y de altura fija; cada columna se desplaza por dentro y la página no crece. En pantallas angostas el tablero se desplaza hacia los lados. La página usa su propio contenedor `cocina` (más ancho que `Pagina`)
  - Finalizados agrupa `recogido` y `no_recogido`, como dice la historia. Los `reembolsado` no aparecen en el tablero
  - Los pedidos con modificaciones se distinguen con una franja y la etiqueta "Con modificaciones" en la tarjeta; el texto completo se ve en el detalle
  - El tablero y el detalle abierto se vuelven a pedir cada 5 segundos (sin WebSockets), igual que el menú; así un pedido nuevo aparece sin recargar
  - El detalle se abre en un panel lateral con la tarjeta como botón; se cierra con el botón o con Escape
  - Solo lectura: avanzar el estado es de HU-09, que probablemente agregue su ruta (por ejemplo `PATCH /api/cocina/pedidos/<id>`) en `cocina_rutas.py`

### HU-09: Cambiar el estado de un pedido
- Estado: implementada; falta probarla en Docker
- Rama y PR: feat/hu-09-estados, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/: models/auditoria.py, repositorios/estado_repositorio.py, servicios/estado_servicio.py, rutas/estado_rutas.py, tests/test_estado.py (nuevos); reglas.py, comun/errores.py y models/__init__.py (solo añadidos)
  - frontend/src/: repositorios/estadoRepositorio.js, servicios/estadoServicio.js, configuracion/avancesCocina.js (nuevos); paginas/cocina/DetallePedido.jsx (botón para avanzar) y PedidosCocina.jsx (recarga el tablero tras el cambio)
- Funciones y endpoints:
  - estado_servicio.cambiar_estado(): bloquea el pedido, valida, guarda y audita en una transacción
  - PATCH /api/cocina/pedidos/<id>/estado: rol cocina; {estado}; 200 con id, estado, advertencia; 400 VAL-02; 401; 403 AUTH-06; 404 PED-03; 422 RN-01, RN-10 o PED-04
- Reglas implementadas: RN-01, RN-10, RN-16 en api/reglas.py
- Pruebas: test_estado.py (8)
- Decisiones o supuestos (no vienen de entrevistas):
  - Se avanza un paso a la vez: pendiente, en_preparacion, preparado, recogido
  - RN-16 cuenta los platos (unidades) de todos los pedidos en preparación incluido el que entra. Decidido al probar; el texto de HU-09 y REGLAS.md ("si ya hay más de 6") debe actualizarse
  - Al pasar a recogido se guarda hora_salida

### HU-10: Abrir y cerrar el local
- Estado: implementada; falta probarla en Docker
- Rama y PR: feat/hu-10-local, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/: repositorios/local_repositorio.py, servicios/local_servicio.py, rutas/local_rutas.py, tests/test_local.py (nuevos); reglas.py y comun/errores.py (solo añadidos)
  - frontend/src/: repositorios/localRepositorio.js, servicios/localServicio.js, paginas/cocina/Local.jsx, rutas/modulos/localRutas.jsx (nuevos); configuracion/vistasPorRol.js ("Local" es un enlace) y estilos/paginas/cocina.css
- Funciones y endpoints:
  - GET /api/cocina/local: rol cocina; local_abierto, platos_deshabilitados, sin_terminar, preparados
  - POST /api/cocina/local/abrir: {habilitar: [plato_id]}; 200; 400 VAL-02; 422 LOC-01
  - POST /api/cocina/local/cerrar: 200 con no_recogidos; 422 RN-07 o LOC-02
- Reglas implementadas: RN-07, RN-08, RN-09 y RN-13
- Pruebas: test_local.py (7)
- Decisiones o supuestos (no vienen de entrevistas):
  - RN-07 y RN-08 miran los pedidos de todos los días, no solo los de hoy
  - Los platos deshabilitados se habilitan solo si se marcan al abrir
  - Pendiente: el tablero de cocina solo muestra pedidos de hoy; un pedido atrasado bloquearía el cierre sin verse
  - Pendiente: una compra simultánea al cierre podría aceptarse; `pedido_servicio` no bloquea la fila de configuracion

### HU-11: Habilitar y deshabilitar platos
- Estado: implementada; falta ejecutar `test_plato.py` y probarla como cocina y como cliente (403)
- Rama y PR: feat/hu-11-platos, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/: repositorios/plato_repositorio.py, servicios/plato_servicio.py, rutas/plato_rutas.py, tests/test_plato.py (nuevos); reglas.py y comun/errores.py (solo añadidos)
  - frontend/src/: repositorios/platoRepositorio.js, servicios/platoServicio.js, paginas/cocina/Platos.jsx, rutas/modulos/platoRutas.jsx (nuevos); configuracion/vistasPorRol.js ("Platos" es un enlace) y estilos/paginas/cocina.css (solo añadidos)
- Funciones y endpoints:
  - plato_servicio.listar(), plato_servicio.cambiar_habilitado()
  - GET /api/cocina/platos: roles cocina y administrador; `nombre`, `habilitado` (true o false), `page` y `page_size` (20 por defecto, máx. 50); 200 con results (id, nombre, descripcion, precio, habilitado), count, page y page_size; ordenados por nombre; 400 VAL-02; 401; 403 AUTH-06
  - PATCH /api/cocina/platos/<id>: roles cocina y administrador; `{habilitado: true|false}`; 200 con el plato; 400 VAL-02; 401; 403 AUTH-06; 404 PLATO-01
- Reglas implementadas: RN-03 (`ROLES_QUE_GESTIONAN_PLATOS` en api/reglas.py); RN-04 ya existía (HU-04 y HU-06): aquí solo se comprueba con pruebas
- Pruebas: test_plato.py (8)
- Decisiones o supuestos (no vienen de entrevistas):
  - Se puede cambiar un plato con el local abierto o cerrado, como pide RN-03 ("en cualquier momento"); con el local cerrado, RN-09 sigue pidiendo confirmar al abrir los que quedaron deshabilitados
  - Repetir el mismo estado responde 200 y no un error: dos personas de cocina pueden tocar el mismo plato sin que una reciba un 422
  - El administrador entra por su propio rol, no solo por tener asignado también el rol cocina
  - El cambio no se guarda en `auditoria`: su columna `accion` solo admite acciones de pedidos y del local (sección 4). Si se quiere auditar, hace falta cambiar el esquema
  - El menú de los clientes ya se vuelve a pedir cada 5 segundos (HU-04), así que el cambio se ve sin recargar; la pantalla de cocina también se vuelve a pedir
  - Los pedidos ya confirmados no se tocan: el cambio solo escribe `plato.habilitado`
  - No hay "crear ni editar platos": es de HU-17

### HU-12: Registrar las porciones del día
- Estado: implementada; falta ejecutar `test_porcion.py` en Docker y probarla como cocina y como cliente (403)
- Rama y PR: feat/hu-12-porciones, #(pendiente)
- Archivos creados o cambiados:
  - backend_django/api/: repositorios/porcion_repositorio.py, servicios/porcion_servicio.py, rutas/porcion_rutas.py, tests/test_porcion.py (nuevos); reglas.py y comun/errores.py (solo añadidos)
  - frontend/src/: repositorios/porcionRepositorio.js, servicios/porcionServicio.js, paginas/cocina/Porciones.jsx, rutas/modulos/porcionRutas.jsx (nuevos); configuracion/vistasPorRol.js ("Porciones del día" es un enlace)
- Funciones y endpoints:
  - porcion_servicio.listar(), porcion_servicio.registrar()
  - GET /api/cocina/porciones: roles cocina y administrador; `nombre`, `page`, `page_size` (20 por defecto, máx. 50); 200 con fecha, local_abierto, results (plato_id, nombre, habilitado, porciones_totales o null, porciones_reservadas, porciones_disponibles), count, page y page_size; 400 VAL-02; 401; 403 AUTH-06
  - PATCH /api/cocina/porciones/<plato_id>: roles cocina y administrador; `{porciones_totales}` entero de 0 a 10000; 200 con la fila del plato; 400 VAL-02; 401; 403 AUTH-06; 404 PLATO-01; 422 RN-15 o POR-01
- Reglas implementadas: RN-15 en api/reglas.py; RN-14 ya existía (HU-06)
- Pruebas: test_porcion.py (6). Pasaron en un entorno simulado con SQLite (login y usuarios sustituidos); falta correrlas en el proyecto
- Decisiones o supuestos (no vienen de entrevistas):
  - Solo se registran las porciones de hoy (fecha en La Paz)
  - El administrador también puede usar los endpoints; la vista del frontend pide el rol cocina
  - Registrar bloquea la fila de configuracion, así nadie abre el local mientras se guarda
  - El cambio de porciones no se guarda en `auditoria`
  - La pantalla se vuelve a pedir cada 5 segundos y conserva lo escrito sin guardar

### HU-13: Ver el historial general
- Estado: implementada; probada en un PostgreSQL 16 local (23 pruebas, 96 000 pedidos); falta levantarla con Docker y probarla en el navegador como finanzas, administrador y cliente (403)
- Rama y PR: feat/hu-13-historial-general, #(pendiente)
- Archivos creados o cambiados:
  - backend_flask/ (nuevo, completo): Dockerfile, .dockerignore, requirements.txt, wsgi.py, api/__init__.py, api/config.py, api/comun/ (errores.py, http.py, tokens.py, autenticacion.py, base_datos.py), api/repositorios/historial_repositorio.py, api/servicios/historial_servicio.py, api/rutas/historial_rutas.py, tests/base.py, tests/test_historial.py
  - frontend/src/: repositorios/finanzasRepositorio.js, servicios/finanzasServicio.js, configuracion/opcionesFinanzas.js, paginas/finanzas/HistorialGeneral.jsx, rutas/modulos/finanzasRutas.jsx, estilos/paginas/finanzas.css (nuevos); estilos/index.css (+1 @import), configuracion/vistasPorRol.js ("Historial general" es un enlace)
  - Infraestructura: docker-compose.yml (servicio `backend_flask` sin `env_file`; el frontend depende de él) y frontend/nginx.conf (`/api/finanzas/` va a Flask)
- Funciones y endpoints:
  - historial_servicio.listar_pedidos()
  - GET /api/finanzas/pedidos: roles finanzas y administrador; `fecha` (un día) o `desde` y/o `hasta` (rango, ambos extremos incluidos), `estado`, `ordering` (creado_en, total, cliente, estado; con `-` para descendente; por defecto `-creado_en`), `page`, `page_size` (20 por defecto, máx. 100); 200 con results (id, creado_en, cliente, estado, total), count, page y page_size; 400 VAL-02; 401 AUTH-05; 403 AUTH-06; cualquier otro método, 405
- Reglas implementadas: ninguna RN (la HU no tiene reglas de negocio); "solo lee" se cumple en tres capas: la ruta solo acepta GET, la conexión se abre en modo lectura y el usuario de la base no tiene permisos de escritura
- Pruebas: backend_flask/tests/test_historial.py (23): acceso (401, 403 por rol, 405, escritura rechazada por la base), formato (400), lista, total, paginación, orden, filtros por fecha, rango y estado, y día en hora de La Paz. Se comprobó que fallan si el día se calcula en UTC o si se pierde el último día del rango
- Decisiones o supuestos (no vienen de entrevistas):
  - Los filtros de fecha son días de La Paz (sección 9); en la base se guarda en UTC y los rangos se convierten a medianoche de La Paz
  - La interfaz ofrece "Todas las fechas", "Un día" y "Rango de fechas"; el servidor acepta `fecha` o `desde`/`hasta`, no ambos
  - Se puede ordenar por fecha, total, cliente y estado; el total sale de la suma de las líneas y se calcula, no se guarda
  - Con 96 000 pedidos, ordenar por total tarda unos 280 ms (suma las líneas de todos los pedidos filtrados); los demás órdenes, menos de 40 ms
  - La lista incluye todos los estados, también `reembolsado`; no se suma ningún total general (qué cuenta como venta lo define HU-14 o la de métricas)
  - La página es de ancho propio (`finanzas`), no usa `Pagina`, para que quepa la tabla; no se actualiza sola (es un historial, no un tablero)
  - Flask usa `POSTGRES_DB`, `FLASK_DB_USER` y `FLASK_DB_PASSWORD` con los mismos nombres que Django, y verifica el token con las mismas reglas (HS256, `iss`, `exp`, `iat`, `sub`)

### HU-18: Ver las métricas
- Estado: implementada; falta ejecutar las pruebas en Docker y probarla en el navegador
- Rama y PR: feat/hu-18-metricas, #(pendiente)
- Archivos creados o cambiados:
  - backend_flask/api/: repositorios/metricas_repositorio.py, servicios/metricas_servicio.py, rutas/metricas_rutas.py (nuevos); backend_flask/tests/test_metricas.py (nuevo)
  - frontend/src/: repositorios/metricasRepositorio.js, servicios/metricasServicio.js, paginas/metricas/Metricas.jsx, rutas/modulos/metricasRutas.jsx, estilos/paginas/metricas.css (nuevos); estilos/index.css (+1 @import), configuracion/vistasPorRol.js ("Métricas" es un enlace a `/metricas`)
- Funciones y endpoints:
  - metricas_servicio.calcular(), metricas_servicio.elegir_extremos()
  - GET /api/finanzas/metricas: solo administrador; `fecha` (un día) o `desde` y/o `hasta` (rango, ambos extremos incluidos); 200 con ingresos, total_platos_vendidos, plato_mas_vendido, plato_menos_vendido (cada uno {id, nombre, cantidad} o null) y platos (todos, de mayor a menor); 400 VAL-02; 401 AUTH-05; 403 AUTH-06; cualquier otro método, 405
- Reglas implementadas: ninguna RN (la HU no tiene reglas de negocio); cálculos de la sección 9; "solo lee" en las tres capas de HU-13
- Pruebas: backend_flask/tests/test_metricas.py: acceso (401, 403 por rol, 405), formato (400), totales sin filtro, un día en hora de La Paz y rango contra SQL aparte, más y menos vendido, reembolsados excluidos, periodo sin ventas, desempate
- Decisiones o supuestos (no vienen de entrevistas):
  - Los criterios de la HU citan la "sección 6", pero los cálculos están en la sección 9
  - Ingresos = suma de líneas de pedidos no `reembolsado` (un `no_recogido` cuenta) menos los `reembolso_parcial`
  - Los reembolsos parciales se asignan al periodo por la fecha de creación del pedido, no por la fecha del reembolso; solo se restan los de pedidos que cuentan como venta, para no restar dos veces un pedido reembolsado del todo
  - `platos` incluye todos los del catálogo, también los que vendieron 0; por eso el menos vendido puede ser uno con 0
  - Empate en más o menos vendido: gana el nombre que va primero en el alfabeto
  - Sin ventas en el periodo: ingresos 0.00, más y menos vendido en null
  - El endpoint vive bajo /api/finanzas/ (nginx ya lo envía a Flask) aunque solo entre el administrador
  - Los filtros de fecha y su validación son los mismos de HU-13 (la ruta importa `_fecha` de historial_rutas.py)
  - La página reutiliza las clases del bloque `finanzas` (filtros y tabla); solo las tarjetas tienen estilo propio (`metricas.css`)

## 15. Al terminar cada HU

- [ ] Las pruebas de sus reglas pasan.
- [ ] Probado como cada rol que interviene: el que debe, y uno que no debe (403). Cuentas en la sección 2.
- [ ] Cada regla implementada tiene su comentario `RN-xx` en la definición, en el uso y en la prueba (sección 5).
- [ ] Sección 11 completada para las reglas de la HU.
- [ ] Fila de la HU completada en la sección 12.
- [ ] Entrada agregada en la sección 14 y estado actualizado en la sección 13.
- [ ] Si cambió el esquema: sección 4 aplicada y diagramas actualizados.
- [ ] Commit con un mensaje claro y Pull Request con `Closes #N`.