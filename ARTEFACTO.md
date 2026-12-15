# Contexto para redactar las historias de usuario

Dec 15, 2026 · @Nov

## Encargo

Redacta las historias de usuario (HU) del sistema usando solo este contexto. No inventes funciones, roles ni reglas.

El enunciado exige que cada HU tenga rol, necesidad, propósito, criterios de aceptación y la entrevista de la que sale. Lo que no se pueda rastrear hasta una entrevista se considera inventado.

Formato de cada HU:

```markdown
### HU-01: Título corto

Como [rol], quiero [necesidad], para [propósito].

**Criterios de aceptación**
- [ ] Condición verificable, incluido qué pasa cuando falla

**Reglas:** RN-xx
**Origen:** Entrevista N: Px
```

- Escribe en español, sin emojis, en formato listo para un issue de GitHub.
- Si una HU se deduce de una respuesta, escribe "Relacionada con Entrevista N: Px".
- Cubre las vistas y funciones de la sección de roles.
- Al final entrega una tabla: entrevista, HU, regla o rol.
- No asignes números de issue ni fechas. Las columnas issue, endpoint y prueba de la trazabilidad se completan después.

## Proyecto y estado

Proyecto final individual de Aplicaciones Web. Sistema de pedidos para recoger de El Cortijo, un restaurante pequeño que hoy trabaja con WhatsApp y papel. Usa React, Django, Flask y PostgreSQL. La defensa vale 80 % y el proyecto presentado 20 %.

Requisitos que afectan a las HU: ingreso con contraseña, Google y GitHub con un mismo token; al menos 4 roles que no entren a vistas ajenas; autorización en ambos servidores; más de 10 reglas; 100 000 registros por tabla del dominio; listas paginadas, filtradas y ordenadas en el servidor; 3 vistas de administración; uso desde celular y teclado; estados de carga, vacío y error; despliegue con HTTPS y subdominios.

| Entregable | Estado |
| --- | --- |
| 3 entrevistas | Hechas el 2026-12-13 |
| Reglas de negocio | 16 redactadas; faltan validación, respuesta de la API y prueba |
| Diagramas: componentes, modelo de datos, autenticación, despliegue y estados | Hechos |
| Informe | Borrador con introducción, roles, arquitectura y despliegue |
| Historias de usuario del sistema | Pendiente: es este encargo |
| Contrato de la API, páginas de decisiones, trazabilidad | Pendiente |
| Informe de lo que salió mal | Pendiente |
| Código y despliegue | Pendiente |

El trabajo se planifica en GitHub Projects: cada issue tiene fecha de inicio y límite, se vincula a su HU y se cierra con un Pull Request. Las tareas de planificación ya propuestas (entrevistas, Figma, diagramas) no son HU del sistema. El Figma está en pausa.

## Roles, vistas y decisiones

Hay un solo inicio de sesión. Solo el cliente se registra por sí mismo; las cuentas de Cocina, Finanzas y Administrador las crea el administrador. Cada rol navega con una barra superior que incluye cuenta y cierre de sesión.

| Rol | Vista | Funciones | Origen |
| --- | --- | --- | --- |
| Cliente | Menú | Ver platos, agregar y quitar del carrito. Con el local cerrado solo ve los platos | E1: P2, P4, P11 |
| Cliente | Carrito | Modificaciones, hora de recojo, total y finalizar compra | E2: P7; E3: P8 |
| Cliente | Historial de compras | Ver sus propios pedidos y su estado | Relacionada con E1: P11 |
| Cliente | Mi cuenta | Ver sus datos y cerrar sesión | Relacionada con E3: P2 |
| Cocina | Pedidos | Columnas Pendiente, En preparación, Preparado y Finalizados; cambiar estado; ver detalle (cliente, teléfono, platos, modificaciones, total) | E2: P1, P3 |
| Cocina | Local y platos | Abrir y cerrar; habilitar y deshabilitar platos | E1: P4; E2: P9 |
| Cocina | Disponibilidad | Registrar porciones del día, solo con el local cerrado | E2: P2; relacionada con E1: P7 |
| Finanzas | Historial general | Todos los pedidos, filtrados por fecha o rango | E1: P13 |
| Finanzas | Última jornada | Pedidos, ganancia total y platos más vendidos (torta con leyenda de cantidades); con el local cerrado permite elegir una fecha | E1: P8, P13 |
| Administrador | Usuarios y roles | Crear cuentas, asignar roles, deshabilitar usuarios | Relacionada con E1: P9 |
| Administrador | Menú y configuración | Crear y editar platos, precios y máximo de platos por pedido | E1: P9; relacionada con P12 |
| Administrador | Métricas | Ingresos, platos vendidos, el más y el menos vendido | E1: P13 |
| Administrador | Auditoría | Quién cambió qué, cuándo y por qué; reembolsos totales o parciales | E1: P14; E3: P4, P7 |

**Estados del pedido**

- Pendiente → En preparación → Preparado → Recogido o No recogido (Cocina; No recogido también por cierre del día).
- Preparado, Recogido o No recogido → Reembolsado (solo Administrador, con motivo).
- No existe Cancelado.

**Decisiones**

- El administrador tiene asignados los demás roles y cambia entre ellos con una segunda barra.
- El pago es simulado: al finalizar la compra el pedido queda pagado y Pendiente.
- Django opera el negocio: autenticación, cliente, cocina, usuarios, menú y registro de reembolsos. Flask solo lee: Finanzas, métricas y consulta de auditoría.
- Las cuentas de Google y GitHub se vinculan por correo verificado; el teléfono se pide antes del primer pedido.
- Mejoras a futuro, sin HU: clientes habituales con pago en efectivo y QR real.

## Reglas de negocio

| N.º | Regla | Origen |
| --- | --- | --- |
| RN-01 | Un pedido solo admite modificaciones al hacerlo; enviado no se cambia | E2: P7, P11 |
| RN-02 | El administrador define el máximo de platos por pedido | Relacionada con E1: P12 |
| RN-03 | Solo Cocina o Administrador habilitan o deshabilitan platos | E2: P9 |
| RN-04 | Un plato deshabilitado no se puede pedir; los pedidos confirmados continúan | E2: P9 |
| RN-05 | La hora de recojo es al menos 30 minutos después de crear el pedido | E2: P10; E3: P8 |
| RN-06 | Máximo 6 platos en preparación a la vez | E2: P5 |
| RN-07 | El total es la suma de los platos, sin descuentos | E1: P8, P9 |
| RN-08 | El local no se cierra con pedidos Pendientes o En preparación | Relacionada con E1: P8 y E3: P5 |
| RN-09 | Un Preparado sin recoger al cierre pasa a No recogido | Relacionada con E3: P5 |
| RN-10 | Al abrir, los platos deshabilitados siguen así hasta confirmarlo | Relacionada con E2: P9 |
| RN-11 | Un Recogido no se modifica; reembolso total lo pasa a Reembolsado, el parcial lo deja Recogido | Relacionada con E1: P14 y E3: P7 |
| RN-12 | Solo el Administrador reembolsa, a pedido del cliente, con motivo y monto | Relacionada con E1: P14 y E3: P4 |
| RN-13 | El pago de un No recogido es ingreso, salvo reembolso | Relacionada con E3: P9 |
| RN-14 | No se aceptan pedidos con el local cerrado | E1: P4 |
| RN-15 | No se piden más porciones que las disponibles en el día | Relacionada con E2: P2, P8 |
| RN-16 | Las porciones del día solo se cambian con el local cerrado | Relacionada con E1: P7 |

## Entrevistas resumidas

E1 es la administradora y cocinera, E2 la cocinera y E3 el ayudante.

| Cita | Lo que se respondió |
| --- | --- |
| E1: P1 | La mayoría de pedidos llega de 12:00 a 15:00 |
| E1: P2 | Pedidos por WhatsApp; se anota hora de ingreso y salida, nombre y teléfono |
| E1: P3 | A veces cocina olvida las modificaciones |
| E1: P4 | Martes a domingo, 7:00 a 16:00; no se piden con el local cerrado |
| E1: P5 | Pago por QR; efectivo ocasional a habituales |
| E1: P6 | Casi nunca cancelan; siempre recogen |
| E1: P7 | Revisan el almacén cada mañana y compran cada 6 días |
| E1: P8 | Ganancias sumando tickets a mano |
| E1: P9 | Sin descuentos; precios revisados por temporada |
| E1: P10 | Envío aparte por Yango |
| E1: P11 | Una página les facilitaría el trabajo |
| E1: P12 | Hoy no hay límite; una vez pidieron 13 platos |
| E1: P13 | Quiere ingresos, platos vendidos, más y menos vendido, y cuadre diario |
| E1: P14 | Errores raros: reembolso o se prepara de nuevo |
| E2: P1 | Recibe ticket y fichas por plato; las cuenta al cierre |
| E2: P2 | Orden de llegada; hay platos ya preparados y al momento |
| E2: P3 | WhatsApp, cocina, preparación y espera de recojo |
| E2: P4 | 5 a 8 minutos preparados; 8 a 15 al momento |
| E2: P5 | Máximo 6 platos a la vez |
| E2: P6 | Avisan en el grupo cuando se acaba un plato |
| E2: P7 | Cambios solo al pedir |
| E2: P8 | El error típico es calcular mal las cantidades |
| E2: P9 | Desactivar platos les sirve; solo cocina o administrador; lo ya pedido sigue |
| E2: P10 | 30 minutos bastan con insumos preparados |
| E2: P11 | Modificar solo al pedir; cancelar solo un habitual |
| E3: P1, P2 | Bolsas con nombre; se pide nombre y teléfono al entregar |
| E3: P3 | QR; efectivo ocasional a habituales; se anota el método |
| E3: P4 | Plato defectuoso: reembolso o reposición, devolviendo el plato |
| E3: P5 | Esperan hasta el cierre; consultan al cliente que no llega |
| E3: P6 | El cliente paga el Yango aparte |
| E3: P7 | Faltó una bolsa y se devolvió el dinero de esos platos |
| E3: P8 | Siempre indican hora de recojo; 30 minutos suele bastar |
| E3: P9 | No se prepara nada sin pagar |
| E3: P10 | Necesita nombre y teléfono del cliente |

## Pendientes y puntos débiles

- Las reglas "Relacionada con" son deducciones. El autor habló con los encargados, pero esas consultas no están anotadas en `respuestas.md`.
- El máximo de platos (RN-02) contradice E1: P12, que dice que hoy no hay límite.
- E2: P11 admite cancelar a un habitual; el diseño no permite cancelar.
- `nit`, apellidos y `es_habitual` están en el modelo de datos sin uso respaldado en este alcance.
- Consultar con el docente si el administrador puede tener los demás roles, y si `plato` cuenta como catálogo frente a los 100 000 registros.
- Los subdominios `elcortijo` y `elcortijoadmin` apuntaban a una IP distinta de la de `elcortijodjango` y `elcortijoflask`.
- El servidor de AWS solo puede estar encendido 3 horas por sesión; el docente lo sabe.
