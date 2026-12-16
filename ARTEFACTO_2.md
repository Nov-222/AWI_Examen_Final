# Artefacto 2: documentación del proyecto El Cortijo

Guía para cualquier IA o persona que complete la **documentación**. Para el código se usa `ARTEFACTO.md`. Este archivo no repite lo que está allí: dice qué documentar, dónde sacar los datos y cómo redactarlo.

## 0. Instrucciones para la IA

- Lee este archivo y `ARTEFACTO.md` (sección 14: registro de avance, es la fuente de lo implementado). Si hace falta, también `HISTORIAS.md` y `REGLAS.md`. No leas el código salvo que una duda no se resuelva con `ARTEFACTO.md`.
- Haz **una tarea de la sección 6 a la vez** y entrega solo los archivos de esa tarea, con su ruta exacta.
- No inventes. Todo debe salir de `ARTEFACTO.md`, de las entrevistas o de una decisión escrita. Si algo no está en esas fuentes, escríbelo como "Relacionada con" o como decisión de diseño, nunca como dicho en una entrevista. Una regla, un rol o una pantalla que no se pueda rastrear hasta una entrevista cuenta como inventada.
- Si algo del código contradice un documento, gana el código (`ARTEFACTO.md`); corrige el documento y avisa.
- No toques el código ni la base de datos. Si ves un error en ellos, anótalo en la respuesta.
- Al terminar una tarea, **borra su línea de la sección 6**. Si descubres una tarea nueva, agrégala.

## 1. Qué pide el enunciado en documentación

| Pedido | Dónde está |
|---|---|
| Entrevistas: al menos 3, con fecha, rol, preguntas, respuestas y evidencia | `docs/entrevistas/` |
| `REGLAS.md`: cada regla con entrevista de origen, cómo se valida, qué responde la API y dónde está su prueba | `REGLAS.md` |
| Roles: qué puede hacer cada uno y de qué entrevista sale | `INFORME.md`, sección 5 |
| Decisiones: reparto Django y Flask, autenticación compartida, generación de datos. Una página por decisión, con alternativas descartadas | `docs/decisiones/` |
| Especificaciones técnicas: arquitectura, modelo de datos, contrato de la API, comunicación entre React, Django y Flask | `INFORME.md`, `docs/diagramas/`, `docs/api/Contrato_API.md` |
| Diagramas: componentes, despliegue, flujo de autenticación con cada método, modelo de datos | `docs/diagramas/` |
| Historias de usuario con rol, necesidad, para qué, criterios y entrevista | `docs/historias/HISTORIAS.md` |
| Trazabilidad: entrevista, historia, regla o rol, issue, endpoint, prueba | `INFORME.md` (sección 12), sale de `ARTEFACTO.md` sección 12 |
| Informe final: toda la documentación y cómo quedó implementada cada parte, con direcciones del despliegue | `INFORME.md` |
| Informe de lo que salió mal | `problemas.md` |

GitHub Projects (issues, fechas, Pull Requests) lo maneja el autor; no es parte de esta tarea.

## 2. Mapa de documentos y cuándo se actualizan

| Archivo | Qué contiene | Fuente de los datos | Se actualiza cuando |
|---|---|---|---|
| `README.md` (raíz) | Qué es, cómo levantarlo, cuentas de prueba, enlaces | `ARTEFACTO.md` sección 2 | Cambia el comando de arranque o las cuentas |
| `INFORME.md` (raíz) | Informe final, secciones en el punto 5 | Todo | Termina cada HU o cambia la arquitectura |
| `REGLAS.md` (raíz) | Reglas RN con origen, validación, respuesta y prueba | `ARTEFACTO.md` secciones 11 y 14 | Se implementa una regla |
| `docs/api/Contrato_API.md` | Todos los endpoints | `ARTEFACTO.md` sección 14 | Se agrega o cambia un endpoint |
| `docs/historias/HISTORIAS.md` | Las 20 historias | Ya hecho | Cambian criterios; marcar las no implementadas |
| `docs/decisiones/Decision_Django_Flask.md` | Por qué ese reparto | `ARTEFACTO.md` sección 1 | Cambia el reparto |
| `docs/decisiones/Decision_Autenticacion.md` | Cómo funciona el token compartido | `ARTEFACTO.md` sección 6 | Cambia el ingreso o el token |
| `docs/decisiones/Decision_Generacion_De_Datos.md` | Cómo y por qué se generaron los datos | `ARTEFACTO.md` sección 7, `db/seed/seed.py` | Cambia el seed o el esquema |
| `docs/diagramas/base-de-datos/` | `Base_de_Datos.md`, `.puml`, `.png` | `db/init/02-schema.sql` | Cambia el esquema |
| `docs/diagramas/diagramas-componentes/` | Componentes | `ARTEFACTO.md` secciones 1 a 3 | Se agrega o cambia un servicio |
| `docs/diagramas/despliegue/` | Despliegue: dominios, servicios y base | `docker-compose.yml`, sección 3 | Cambia el despliegue |
| `docs/diagramas/flujo-autenticacion/` | Autenticación con cada método | `ARTEFACTO.md` sección 6 | Cambia el ingreso |
| `docs/diagramas/maquina-estados/Maquina_de_Estados.md` | Estados del pedido | `ARTEFACTO.md` sección 8 | Cambian los estados |
| `docs/entrevistas/` | `encuestados.md`, `preguntas.md`, `respuestas.md`, `muestras.md` | Ya hecho | No cambia |
| `problemas.md` (raíz) | Informe de lo que salió mal | Lo vivido | Ocurre un problema |

Los PNG de los diagramas los exporta el autor desde los `.puml` (plantuml.com). La IA entrega los `.puml` y avisa cuáles hay que exportar de nuevo.

## 3. Datos de referencia

**Entrevistas** (las tres del 2026-12-13; la evidencia está en la carpeta de Drive enlazada desde `muestras.md`)

| Código | Persona | Rol |
|---|---|---|
| E1 | Nancy Pamela Lara Pradel | Administradora y cocinera (P1 a P14) |
| E2 | Veronica Lara Pradel | Cocinera (P1 a P11) |
| E3 | Aaron Cuellar Lara | Ayudante (P1 a P10) |

Los roles describen funciones, no personas: en el negocio, una persona cumple varias.

**Roles del sistema:** `cliente`, `cocina`, `finanzas`, `administrador`. "Ayudante" no es un rol. El administrador tiene asignados los otros tres.

**Reglas vigentes (14):** RN-01 a RN-05, RN-07 a RN-11, RN-13 a RN-16. Descartadas: RN-06, RN-12 y RN-17 (explicadas en `REGLAS.md`).

**Cifras del seed:** 100 004 usuarios, 100 007 filas de `usuario_rol`, 100 000 pedidos, unas 165 000 líneas de detalle, unas 308 000 filas de auditoría, 8 760 de `disponibilidad_diaria`, 8 platos, 4 roles, 1 configuración, unas 29 900 identidades. Tres años simulados (2023-12-16 a 2026-12-14). `token_refresco` y `codigo_oauth` quedan vacías.

**Despliegue previsto:** AWS EC2 y FreeDNS en `chickenkiller.com`; subdominios `elcortijo` (React), `elcortijoadmin` (panel), `elcortijodjango` y `elcortijoflask`. El navegador usa un solo origen (`/api` hacia Django, `/servicios` hacia Flask). El servidor solo puede estar encendido 3 horas por sesión.

**Estructura de `INFORME.md`:** 1 Introducción, 2 Problema, 3 Solución, 4 Acceso, 5 Roles y vistas, 6 Comportamiento común, 7 Alcance (con mejoras a futuro), 8 Tecnologías (con el reparto Django y Flask), 9 Arquitectura (9.1 componentes, 9.2 autenticación, 9.3 despliegue, 9.4 base de datos y datos de prueba), 10 Documentación. Se agregan: 11 Cómo quedó implementada cada parte, 12 Trazabilidad, 13 Direcciones del despliegue.

## 4. Reglas de redacción

- Español. **Sin emojis** en el informe ni en el README.
- Tono directo y concreto; sin adjetivos de relleno.
- "Relacionada con E1: P7" cuando algo se deduce de una respuesta sin que la persona lo dijera. "E1: P7" solo cuando lo dijo.
- Nombres de archivos: letras, dígitos, guion y guion bajo. Respetar mayúsculas de la estructura actual (por ejemplo `Diagrama_de_Componentes.puml` con "de" en minúscula, tal como está).
- Una decisión por archivo, una página, con las alternativas que se descartaron y por qué.
- Si una historia no se implementó, no se borra: se marca "no implementada" en `HISTORIAS.md` y se lista en la sección 7 del informe como alcance futuro.
- Los estados y roles se escriben en minúscula con guion bajo cuando se habla de la base de datos o de la API (`en_preparacion`).

## 5. Plantillas

**Endpoint en `Contrato_API.md`**

```
### POST /api/pedidos
- Historia: HU-06. Rol: cliente.
- Entrada: { platos: [{plato_id, cantidad}], modificaciones, hora_recojo }
- Salida 201: { id, estado, pagado, total, ... }
- Errores: 400 VAL-02; 401; 403 AUTH-06; 404 PED-01; 422 RN-13, RN-04, RN-02, RN-05, RN-14
```

**Decisión** (una página): Problema, Decisión, Alternativas descartadas (con el motivo de cada una), Consecuencias y límites.

**Problema en `problemas.md`**: Fecha, Qué pasó, Por qué pasó, Cómo se solucionó, Qué se haría distinto.

**Regla en `REGLAS.md`**: Origen (entrevista), Cómo se valida (archivo y función), Respuesta de la API (código HTTP y `code`), Prueba (archivo y nombre).

**Fila de trazabilidad**: Entrevista, Historia, Regla o rol, Issue, Endpoint, Prueba. Las historias, reglas, endpoints y pruebas salen de `ARTEFACTO.md` sección 12; el número de issue lo pone el autor.

## 6. Pendientes de documentación (borrar cada línea al cumplirla)

**Ahora, con lo implementado (HU-00 a HU-08)**

- [ ] `Base_de_Datos.md`, `Diagrama_Base_De_Datos.puml`: agregar `token_refresco` y `codigo_oauth`; formato de `motivo` en `auditoria`
- [ ] `Decision_Generacion_De_Datos.md`: cifras nuevas, tablas de sesión vacías, comando de arranque y de carga
- [ ] `Decision_Autenticacion.md`: refresco en `sessionStorage` (alternativa descartada: cookie `HttpOnly`), código de un solo uso, refresco revocable, Auth0 y RS256 descartados
- [ ] `Diagrama_De_Componentes`: nginx y React en un contenedor; contenedor `seed`
- [ ] `Diagrama_De_Despliegue`: contenedores reales y puertos
- [ ] `Diagrama_De_Autenticacion`: revisar que muestre cada método, el canje del código, el refresco y la revocación
- [ ] `docs/api/Contrato_API.md` (nuevo): endpoints de HU-01 a HU-08
- [ ] `REGLAS.md`: columnas de validación, respuesta y prueba para RN-01, 02, 04, 05 y 13 y 14
- [ ] `INFORME.md`: subsección 9.4; sección 4 (código de un solo uso); sección 8 (nginx sirve React); sección 11 con HU-00 a HU-08
- [ ] `README.md` (nuevo, raíz)
- [ ] `problemas.md` (nuevo, raíz) con los problemas ya vividos: IP de FreeDNS distintas, tablas de sesión que faltaban en el diseño, imagen vieja del seed, healthcheck antes de terminar de crear las tablas, puerto 5433 bloqueado en Windows, regla RN-12 contradictoria y reglas descartadas
- [ ] `encuestados.md`: completar "[n] platos"; `muestras.md`: el enlace de Drive debe ser público

**Cuando se implemente cada historia pendiente** (agregar su línea al implementarla)

- [ ] Contrato, `REGLAS.md`, sección 11 del informe y diagrama de componentes: cada HU nueva de Flask, administración, cocina y finanzas
- [ ] Diagrama de componentes y de despliegue: cuando exista el servicio `backend_flask`
- [ ] `Decision_Django_Flask.md`: ejemplos reales de lo que hace cada servidor, ya con Flask funcionando

**Al final**

- [ ] `INFORME.md`: sección 12 (trazabilidad completa con números de issue), sección 13 (direcciones del despliegue), tiempos medidos con 100 000 registros, mejoras a futuro
- [ ] Diagramas finales con subdominios y HTTPS
- [ ] `HISTORIAS.md`: marcar las historias no implementadas
- [ ] Revisar que no queden enlaces rotos ni contradicciones entre documentos

## 7. Al terminar una tarea

- [ ] Los nombres y enlaces coinciden con la estructura de carpetas actual (`Estructura.md`)
- [ ] No contradice `ARTEFACTO.md`
- [ ] Nada se presenta como dicho en una entrevista sin que lo esté
- [ ] Sin emojis; en `.puml`, tablas con nombres en minúscula
- [ ] Se borró la línea de la sección 6
