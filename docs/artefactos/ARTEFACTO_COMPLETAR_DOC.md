# ARTEFACTO_COMPLETAR_DOC.md
# Guía para completar la documentación hasta HU-13 y HU-18 — El Cortijo

Instrucciones para la IA que redactará los documentos faltantes y completará el informe con lo implementado hasta la fecha (HU-00 a HU-13 y HU-18).

## 0. Reglas estrictas
- Fuente de verdad técnica: `ARTEFACTO.md` (secciones 1 a 14).
- Fuente de verdad de negocio: `docs/entrevistas/respuestas.md` y `REGLAS.md`.
- **Alcance real implementado (qué SÍ documentar como hecho):**
  - Infraestructura y volumen: **HU-00** (`db`, `seed`, `backend_django`, `backend_flask`, `frontend` con Nginx).
  - Django (operación): **HU-01** (login, OAuth Google/GitHub, canje de código, refresh), **HU-02** (registro, completar perfil), **HU-03** (cuenta, logout), **HU-04** (menú), **HU-05** (carrito), **HU-06** (crear pedido), **HU-07** (mis pedidos), **HU-08** (tablero cocina), **HU-09** (cambio de estado pedido), **HU-10** (abrir/cerrar local), **HU-11** (habilitar/deshabilitar platos), **HU-12** (porciones del día).
  - Flask (análisis, solo lectura): **HU-13** (historial general `GET /api/finanzas/pedidos`), **HU-18** (métricas `GET /api/finanzas/metricas`).
- **Alcance NO implementado aún (documentar como pendiente / fuera de esta entrega):**
  - **HU-14** (última jornada con gráfico), **HU-15** (selector visual de cambio de rol para admin), **HU-16** (gestión de usuarios y roles), **HU-17** (crear/editar platos y cambiar `max_platos_pedido`), **HU-19** (registrar reembolsos, `RN-11`), **HU-20** (consulta de auditoría) y **Despliegue productivo en AWS EC2 con HTTPS**.
- No inventes endpoints, ni métricas de tiempo no medidas, ni URLs activas en AWS si aún no se levantó la instancia. Deja marcadores `[PENDIENTE DE EJECUCIÓN / MEDICIÓN]` donde falte correr pruebas en Docker o desplegar.
- Español directo, sin adjetivos de relleno, **sin emojis**.

## 1. Documentos nuevos y secciones a generar

### 1.1 `docs/api/Contrato_API.md` (archivo nuevo)
Documentar todos los endpoints reales implementados en Django y Flask, agrupados por módulo, usando el formato:
- `MÉTODO /ruta`
- Historia y Roles permitidos
- Parámetros / Cuerpo de entrada
- Respuesta exitosa (código HTTP y estructura JSON)
- Errores posibles (`400 VAL-01/02`, `401 AUTH-01..05`, `403 AUTH-06/PERFIL-01/PED-02`, `404 PED-01/PED-03/PLATO-01`, `422 RN-xx/LOC-01/LOC-02/PED-04/POR-01`)

Endpoints a incluir obligatoriamente (extraídos de `ARTEFACTO.md` sección 14):
1. **Autenticación y cuenta (Django):** `POST /api/auth/login`, `POST /api/auth/refresh`, `GET /api/auth/oauth/<google|github>/login`, `GET /api/auth/oauth/<proveedor>/callback`, `POST /api/auth/canjear-codigo`, `POST /api/auth/registro`, `PATCH /api/cuenta/perfil`, `GET /api/cuenta`, `POST /api/auth/logout`.
2. **Cliente (Django):** `GET /api/menu`, `POST /api/pedidos`, `GET /api/mis-pedidos`, `GET /api/mis-pedidos/<id>`.
3. **Cocina (Django):** `GET /api/cocina/pedidos`, `GET /api/cocina/pedidos/<id>`, `PATCH /api/cocina/pedidos/<id>/estado`, `GET /api/cocina/local`, `POST /api/cocina/local/abrir`, `POST /api/cocina/local/cerrar`, `GET /api/cocina/platos`, `PATCH /api/cocina/platos/<id>`, `GET /api/cocina/porciones`, `PATCH /api/cocina/porciones/<plato_id>`.
4. **Finanzas y Métricas (Flask, solo lectura):** `GET /api/finanzas/pedidos`, `GET /api/finanzas/metricas`.

### 1.2 `README.md` (archivo nuevo en raíz)
Incluir:
- Descripción breve del sistema (El Cortijo) y arquitectura (React + Django + Flask + PostgreSQL + Docker Compose + Nginx).
- Requisitos previos (Docker, Docker Compose, claves OAuth opcionales).
- Configuración de `.env` a partir de `.env.example` (tabla de variables de `ARTEFACTO.md` sección 2).
- Comandos exactos para levantar (`docker compose up -d --build`), verificar estado (`docker compose ps`), recargar seed (`docker compose run --rm -e SEED_FORZAR=1 seed`) y correr pruebas de Django y Flask.
- Tabla de cuentas de prueba (`nancy@elcortijo.test`, `veronica@elcortijo.test`, `aaron@elcortijo.test`, `finanzas@elcortijo.test`, `cliente1@example.com`..`cliente100000@example.com`) y enlace a `docs/api/Contrato_API.md` e `INFORME.md`.

### 1.3 `problemas.md` (archivo nuevo en raíz)
Redactar con la estructura `Fecha | Qué pasó | Por qué pasó | Cómo se solucionó | Qué se haría distinto` los problemas reales registrados en `ARTEFACTO.md` y `ARTEFACTO_2.md`:
1. **Tablas de sesión faltantes en el esquema inicial (`token_refresco` y `codigo_oauth`):** `DJANGO_DB_USER` no tiene permisos DDL y `managed = False`; se agregaron en `02-schema.sql`, se revocó acceso a Flask en `04-permisos.sh` y se incluyeron en `TRUNCATE` de `seed.py`.
2. **Healthcheck de PostgreSQL marcando listo antes de terminar `initdb`:** `pg_isready` respondía éxito durante el arranque temporal; se corrigió con `pg_isready -h 127.0.0.1` en `docker-compose.yml`.
3. **Imagen desactualizada del servicio `seed`:** al modificar `db/seed/seed.py`, `docker compose up` usaba la imagen cacheada; requiere `docker compose build seed`.
4. **Puerto 5433 bloqueado/reservado en Windows:** conflictos con rangos de puertos dinámicos de Hyper-V/WSL2 en local.
5. **Regla `RN-12` y `RN-06` contradictorias o redundantes:** `RN-06` (bloqueo estricto a 6 platos) frenaría pedidos grandes, por lo que pasó a advertencia (`RN-16`); `RN-12` y `RN-17` eran definiciones de cálculo y no restricciones operativas.
6. **Vaciado de carrito en React al navegar (`useCarrito`):** cambiar solo estado React no persistía antes de desmontar la vista; se resolvió con `vaciar()` escribiendo de inmediato en `sessionStorage`.
7. **Pruebas de Django en SQLite vs. PostgreSQL:** SQLite no valida concurrencia real en el `UPDATE` atómico de porciones (`RN-14`) ni zonas horarias `America/La_Paz` igual que PostgreSQL.
8. **IPs distintas en subdominios de FreeDNS:** durante la preparación de despliegue, dos subdominios apuntaban a IPs diferentes.

### 1.4 `docs/decisiones/Decision_Django_Flask.md` (ampliación)
- Agregar sección **Implementación verificada en código** citando los módulos reales: Django (`api/reglas.py`, `pedido_servicio.py`, `estado_servicio.py`, `local_servicio.py`, `plato_servicio.py`, `porcion_servicio.py`) y Flask (`backend_flask/api/servicios/historial_servicio.py`, `metricas_servicio.py`, `base_datos.py` en modo solo lectura con usuario `FLASK_DB_USER`).

### 1.5 `INFORME.md` (agregar secciones 10 a 13)
- En **Sección 7 (Alcance - Mejoras a futuro / Pendientes):** listar explícitamente las HUs no implementadas aún (HU-14, HU-15, HU-16, HU-17, HU-19 y HU-20).
- **Sección 10 (Documentación):** agregar enlace a `[Contrato de la API](docs/api/Contrato_API.md)` y `[Informe de problemas](problemas.md)`.
- **Sección 11 (Cómo quedó implementada cada parte):** detallar por bloque funcional (Base de datos y seed, Autenticación y cuentas, Módulo Cliente, Módulo Cocina, Módulo Finanzas y Métricas en Flask, Frontend React y Nginx) basándose en `ARTEFACTO.md` sección 14.
- **Sección 12 (Trazabilidad):** trasladar la tabla completa de `ARTEFACTO.md` sección 12 (`HU-00` a `HU-20`), dejando `Issue` como `(pendiente de asignar en GitHub)` y marcando en `Endpoint` / `Prueba` como `(no implementada aún)` las filas `HU-14, 15, 16, 17, 19, 20`.
- **Sección 13 (Direcciones del despliegue):** documentar las URLs locales activas (`http://localhost:5173`, `/api/...`, `/api/finanzas/...`) y la arquitectura de subdominios prevista en `chickenkiller.com` indicando su estado pendiente de despliegue.

## 2. Cola de ejecución paso a paso
- [ ] **Tarea D-01:** Crear `docs/api/Contrato_API.md` con todos los endpoints de HU-01 a HU-13 y HU-18.
- [ ] **Tarea D-02:** Crear `README.md` en la raíz del proyecto.
- [ ] **Tarea D-03:** Crear `problemas.md` en la raíz del proyecto.
- [ ] **Tarea D-04:** Actualizar `docs/decisiones/Decision_Django_Flask.md` con la implementación real de ambos backends.
- [ ] **Tarea D-05:** Completar `INFORME.md` (secciones 7, 10, 11, 12 y 13).