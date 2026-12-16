# Trazabilidad

Conecta cada entrevista con su historia de usuario, sus reglas o rol, su issue, su Pull
Request, sus endpoints y sus pruebas.

Cada historia de usuario se gestiona como un issue de GitHub. Las preguntas citadas (por
ejemplo, E1: P4) están en [entrevistas](entrevistas/respuestas.md), las historias en
[HISTORIAS.md](historias/HISTORIAS.md) y las reglas en [REGLAS.md](../REGLAS.md).

## Historias implementadas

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

## Historias pendientes

Todavía no tienen endpoint ni pruebas propias que cubran la historia.

| Entrevista | Historia | Rol / Reglas | Servidor | Issue |
|---|---|---|---|---|
| E1: P8 y P13 | HU-14: Ver la última jornada | Finanzas | Flask | Sin confirmar |
| Relacionada con E1: P2, P8 y P9 | HU-15: Cambiar entre roles | Administrador | Django y React | Sin confirmar |
| Relacionada con E1: P9 | HU-16: Gestionar usuarios y roles | Administrador | Django | Sin confirmar |
| E1: P9; relacionada con E1: P12 | HU-17: Gestionar menú y configuración | Administrador (`RN-02`) | Django | Sin confirmar |
| E1: P6 y P14; E3: P4 y P7 | HU-19: Registrar un reembolso | Administrador (`RN-10`, `RN-11`) | Django | Sin confirmar |
| E1: P14; E3: P4 y P7 | HU-20: Consultar la auditoría | Administrador | Flask | Sin confirmar |

## Reglas y sus historias

| Regla | Historias | Issues |
|---|---|---|
| RN-01 | HU-05, HU-06, HU-09 | [#27](https://github.com/Nov-222/AWI_Examen_Final/issues/27), [#28](https://github.com/Nov-222/AWI_Examen_Final/issues/28), [#31](https://github.com/Nov-222/AWI_Examen_Final/issues/31) |
| RN-02 | HU-05, HU-06 (configurarlo: HU-17, pendiente) | [#27](https://github.com/Nov-222/AWI_Examen_Final/issues/27), [#28](https://github.com/Nov-222/AWI_Examen_Final/issues/28) |
| RN-03 | HU-11 | [#33](https://github.com/Nov-222/AWI_Examen_Final/issues/33) |
| RN-04 | HU-04, HU-06, HU-11 | [#26](https://github.com/Nov-222/AWI_Examen_Final/issues/26), [#28](https://github.com/Nov-222/AWI_Examen_Final/issues/28), [#33](https://github.com/Nov-222/AWI_Examen_Final/issues/33) |
| RN-05 | HU-05, HU-06 | [#27](https://github.com/Nov-222/AWI_Examen_Final/issues/27), [#28](https://github.com/Nov-222/AWI_Examen_Final/issues/28) |
| RN-07 | HU-10 | [#32](https://github.com/Nov-222/AWI_Examen_Final/issues/32) |
| RN-08 | HU-10 | [#32](https://github.com/Nov-222/AWI_Examen_Final/issues/32) |
| RN-09 | HU-10 | [#32](https://github.com/Nov-222/AWI_Examen_Final/issues/32) |
| RN-10 | HU-09 (reembolso: HU-19, pendiente) | [#31](https://github.com/Nov-222/AWI_Examen_Final/issues/31) |
| RN-11 | HU-19 (pendiente) | Sin confirmar |
| RN-13 | HU-04, HU-05, HU-06, HU-10 | [#26](https://github.com/Nov-222/AWI_Examen_Final/issues/26), [#27](https://github.com/Nov-222/AWI_Examen_Final/issues/27), [#28](https://github.com/Nov-222/AWI_Examen_Final/issues/28), [#32](https://github.com/Nov-222/AWI_Examen_Final/issues/32) |
| RN-14 | HU-06, HU-12 | [#28](https://github.com/Nov-222/AWI_Examen_Final/issues/28), [#34](https://github.com/Nov-222/AWI_Examen_Final/issues/34) |
| RN-15 | HU-12 | [#34](https://github.com/Nov-222/AWI_Examen_Final/issues/34) |
| RN-16 | HU-09 | [#31](https://github.com/Nov-222/AWI_Examen_Final/issues/31) |