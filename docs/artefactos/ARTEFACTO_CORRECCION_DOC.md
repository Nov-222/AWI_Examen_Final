# ARTEFACTO_CORRECCION_DOC.md
# Guía de corrección documental — Sistema de pedidos El Cortijo

Instrucciones para la IA que corregirá los errores e inconsistencias detectados en la documentación existente del repositorio.

## 0. Reglas de trabajo
- Lee este archivo y `ARTEFACTO.md` (fuente de verdad del código implementado: HU-00 a HU-13 y HU-18).
- Ejecuta **una tarea a la vez** en el orden de la sección 2. Entrega el archivo completo listo para reemplazar en su ruta exacta.
- **No inventes nada.** Todo dato técnico sale de `ARTEFACTO.md` y `REGLAS.md`; toda justificación de negocio sale de `docs/entrevistas/respuestas.md`.
- Español neutro, directo, sin adjetivos de relleno y **sin emojis**.
- En archivos `.puml`, los nombres de tablas van en minúscula (`token_refresco`, `codigo_oauth`). Avisa al usuario qué archivos `.png` debe re-exportar desde PlantUML.

## 1. Mapa de errores detectados (código vs. documentación)

| Archivo afectado | Error o desajuste actual | Corrección exacta requerida |
|---|---|---|
| `docs/entrevistas/encuestados.md` | Dice `ofrece 8 platos` o tiene corchetes alrededor del número | Escribir `8` sin corchetes |
| `docs/historias/HISTORIAS.md` | En HU-14 y HU-18 dice `cálculos de ARTEFACTO.md, sección 6`; en HU-09 dice `si ya hay más de 6 platos` | Cambiar `sección 6` por `sección 9` en HU-14 y HU-18. En HU-09 aclarar que `RN-16` cuenta los platos en preparación **incluido el pedido que entra** |
| `REGLAS.md` | Solo tiene 3 columnas (`N.º`, `Regla`, `Origen`) y en `RN-16` dice `si ya hay más de 6` sin aclarar que incluye el pedido entrante | Agregar columnas `Cómo se valida`, `Respuesta de la API` y `Prueba` usando `ARTEFACTO.md` sección 11 (para RN-01 a RN-05, RN-07 a RN-10, RN-13 a RN-16; dejar `RN-11` marcada como pendiente de HU-19). Actualizar texto de `RN-16` |
| `docs/diagramas/base-de-datos/Base_de_Datos.md` y `Diagrama_Base_De_Datos.puml` | Faltan las tablas `token_refresco` y `codigo_oauth`; falta explicar el formato de `auditoria.motivo` en `cambio_estado`; enlace dice `[modelo-datos.puml]` | Agregar `token_refresco` (`jti PK`, `usuario_id FK`, `expira_en`, `revocado`) y `codigo_oauth` (`codigo_hash PK`, `usuario_id FK`, `expira_en`) relacionadas con `usuario` (`1 a muchos`), aclarando que solo Django accede a ellas. Documentar `auditoria.motivo` (`estado_anterior->estado_nuevo`). Corregir texto del enlace a `[Diagrama_Base_De_Datos.puml]` |
| `docs/decisiones/Decision_Generacion_De_Datos.md` | Dice `100 003` usuarios y `100 006` `usuario_rol`; omite `token_refresco` y `codigo_oauth`; comandos de arranque desactualizados | Actualizar a `100 004` usuarios (personal + 100 000 clientes) y `100 007` filas en `usuario_rol`. Agregar fila indicando que `token_refresco` y `codigo_oauth` quedan vacías en el seed. Actualizar comandos a `docker compose up -d --build` y `docker compose run --rm -e SEED_FORZAR=1 seed` |
| `docs/decisiones/Decision_Autenticacion.md` | Omite detalles implementados en HU-01/02/03: almacenamiento de `refresh_token` en `sessionStorage`, revocación en `token_refresco`, `codigo_oauth` con SHA-256 y 60s de TTL, y paso obligatorio de teléfono (`HU-02`) | Incorporar estos puntos en *Decisión* y agregar en *Alternativas descartadas*: `Cookie HttpOnly para refresh_token` (descartada por simplicidad de despliegue sin CORS en un solo origen) |
| `docs/diagramas/flujo-autenticacion/Diagrama_De_Autenticacion.puml` y `.md` | Usa endpoints ficticios (`/auth/login`, `/auth/google`, `/auth/github`) y omite `refresh_token`, `logout` y completar perfil | Actualizar rutas reales: `POST /api/auth/login`, `GET /api/auth/oauth/<google\|github>/login`, `GET /api/auth/oauth/<proveedor>/callback`, `POST /api/auth/canjear-codigo`, `POST /api/auth/refresh`, `POST /api/auth/logout` y `PATCH /api/cuenta/perfil`. Incluir respuesta con `access_token` + `refresh_token` y flujo de renovación/cierre de sesión |
| `docs/diagramas/diagramas-componentes/Diagrama_de_Componentes.puml` y `.md` | Omite el contenedor `frontend` (Nginx sirviendo React y enrutando `/api/` a Django y `/api/finanzas/` a Flask) y el contenedor `seed`; muestra vistas aún no implementadas sin distinguirlas | Incorporar `Nginx (frontend)` como punto único de entrada desde el navegador (sin CORS) y `seed` hacia PostgreSQL. Señalar claramente qué módulos están activos (HU-00 a HU-13, HU-18) y cuáles corresponden a alcance/HU restantes |
| `docs/diagramas/despliegue/Diagrama_De_Despliegue.puml` y `.md` | Separa React y Nginx como dos contenedores distintos y omite `seed` y el entorno local | Unificar `Nginx + React compilado` en el contenedor `frontend`, agregar el contenedor `seed` (ejecución única al iniciar volumen vacío) y documentar tanto el mapeo local (`WEB_PORT=5173`) como el despliegue objetivo en AWS EC2 (`80/443`, `chickenkiller.com`, límite de 3h por sesión) |
| `INFORME.md` | Tiene `100 003` usuarios en sección 9.4; omite Nginx/React en sección 8 y `codigo_oauth` en sección 4 | Corregir `100 004` usuarios en 9.4, explicar el código de un solo uso y completar perfil en sección 4, y precisar en sección 8 que `frontend` (Nginx) sirve React y enruta `/api/finanzas/` a Flask y `/api/` a Django |

## 2. Cola de ejecución paso a paso (marcar al completar)
- [ ] **Tarea C-01:** Corregir `docs/entrevistas/encuestados.md` y `docs/historias/HISTORIAS.md`.
- [ ] **Tarea C-02:** Completar `REGLAS.md` con validación, códigos de respuesta y pruebas de las 13 reglas implementadas + estado de `RN-11`.
- [ ] **Tarea C-03:** Actualizar `docs/diagramas/base-de-datos/Base_de_Datos.md` y `Diagrama_Base_De_Datos.puml`.
- [ ] **Tarea C-04:** Actualizar `docs/decisiones/Decision_Generacion_De_Datos.md` y `docs/decisiones/Decision_Autenticacion.md`.
- [ ] **Tarea C-05:** Actualizar `docs/diagramas/flujo-autenticacion/Diagrama_De_Autenticacion.puml` y `.md`.
- [ ] **Tarea C-06:** Actualizar `docs/diagramas/diagramas-componentes/Diagrama_de_Componentes.puml` y `.md`.
- [ ] **Tarea C-07:** Actualizar `docs/diagramas/despliegue/Diagrama_De_Despliegue.puml` y `.md`.
- [ ] **Tarea C-08:** Corregir secciones 4, 8 y 9.4 de `INFORME.md`.