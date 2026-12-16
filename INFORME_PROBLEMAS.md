# Informe de lo que salió mal

Proyecto: sistema de pedidos El Cortijo (React, Django, Flask y PostgreSQL).
Fecha del informe: 2026-12-16, día de la presentación.

## Resumen

Las entrevistas se hicieron el 2026-12-13 y la presentación es el 2026-12-16: el proyecto se
construyó en tres días. En ese tiempo se completaron las historias de usuario **HU-00, HU-01 a
HU-13 y HU-18**. Quedaron sin hacer **HU-14, HU-15, HU-16, HU-17, HU-19 y HU-20**, y el despliegue
en internet no se hizo.

Hubo tres problemas principales: la organización del tiempo, la decisión de sacrificar historias
el día de la presentación y el uso excesivo de los archivos de contexto (`ARTEFACTO.md`). El
cuarto apartado recoge otros problemas que aparecieron al revisar el repositorio.

## 1. Mala organización del tiempo

**Qué pasó.** El responsable del proyecto planificó mal el trabajo y lo desarrolló en tres días.
No alcanzó a completar todas las historias de usuario. Se hicieron primero las de acceso, cliente
y cocina, y las de administración quedaron al final, sin tiempo.

**Por qué pasó.** El trabajo se concentró en los días previos a la entrega en lugar de repartirse
a lo largo del curso. No hubo un plan con fechas por historia, ni un orden que asegurara que
cada requisito del enunciado tuviera al menos una versión mínima antes de pulir otros.

**Cómo se solucionó.** No se solucionó del todo. Se priorizaron las historias que sostienen el
flujo completo (ingresar, pedir, cocinar, consultar finanzas) y se documentó con honestidad lo
que no se hizo (ver el apartado 2).

**Qué haría distinto.**
- Empezar con un plan de fechas por historia desde la primera semana.
- Construir primero una versión mínima de cada requisito, incluido el despliegue, y recién
  después mejorar lo ya hecho.
- Dejar el despliegue para antes del último día: es la parte que más depende de factores
  externos (dominios, certificados, claves de OAuth).

## 2. Sacrificio de historias de usuario el día de la presentación

**Qué pasó.** Como la presentación es hoy, se decidió sacrificar las historias que faltaban en
lugar de entregarlas a medias:

| Historia | Qué era |
|---|---|
| HU-14 | Última jornada (Finanzas) |
| HU-15 | Cambio de rol en la barra del administrador |
| HU-16 | Gestión de usuarios y roles |
| HU-17 | Gestión de menú y configuración |
| HU-19 | Registro de reembolsos (RN-11) |
| HU-20 | Consulta de auditoría |

**Por qué pasó.** Con el tiempo que quedaba no era posible terminarlas, probarlas y documentarlas
a la vez. Se prefirió que lo entregado estuviera terminado y con pruebas, en vez de agregar
pantallas sin probar.

**Consecuencias en los requisitos.**

| Requisito | Efecto |
|---|---|
| 3. Roles con vistas propias | Cumple en lo esencial, pero Finanzas tiene 1 de 2 vistas y Administración 1 de 5 |
| 4. Reglas de negocio | Se cumple (13 reglas implementadas); RN-11 queda sin implementar |
| 7. Panel de administración | Parcial: solo existe Métricas, de las 3 vistas que pide el enunciado |
| 11. Despliegue | No cumplido |

**Casillas que no se marcaron en el issue maestro.** Por esas historias sacrificadas, estas casillas
de `ISSUE_MAESTRO.md` quedaron sin marcar, porque el issue solo se marca con el trabajo terminado
y probado:

| Requisito | Casilla sin marcar | Historias que la completarían |
|---|---|---|
| Req 3 | Vistas de React por rol (Finanzas tiene 1 de 2 vistas y Administración 1 de 5) | HU-14, 15, 16, 17, 19 y 20 |
| Req 4 | RN-11 implementada, centralizada y con prueba | HU-19 |
| Req 7 | Vista 1 (usuarios y roles) y Vista 3 (auditoría) | HU-16 y HU-20 |
| Req 7 | Desplegado en el subdominio de administración | Despliegue |

La casilla de Req 3 sobre el bloqueo de rutas de otros roles sí quedó marcada, porque eso ya
funciona con las vistas que existen.

**Cómo se solucionó.** Las historias quedaron escritas en `docs/historias/HISTORIAS.md` y
listadas como mejoras a futuro en `INFORME.md`, para que lo pendiente sea visible y no parezca
terminado.

**Qué haría distinto.** Decidir el recorte al inicio, no el último día: elegir desde el comienzo
cuáles tres vistas de administración se harían para cumplir el requisito 7, y dejar el resto
como opcional. Esa decisión habría asegurado el mínimo del enunciado.

## 3. Uso excesivo de los archivos de contexto (Artefactos)

**Qué pasó.** Se dedicó mucho esfuerzo a escribir y mantener archivos de contexto para guiar el
desarrollo: `ARTEFACTO.md` (unos 72 KB), `ARTEFACTO_2.md` y `PENDIENTES.md`. Se usaron de más:
crecieron mucho y consumieron tiempo que pudo ir a las historias que faltaron.

**Por qué pasó.** Se confió en que más contexto escrito haría el trabajo más ordenado y rápido,
y no se puso un límite al tamaño ni al tiempo dedicado a mantenerlos. Además hubo que
mantenerlos al día: con el ritmo de tres días, `PENDIENTES.md` quedó atrasado respecto del
código (indica HU-08 como "en curso" cuando ya estaban hechas hasta HU-13 y HU-18).

**Cómo se solucionó.** Se tomó el código del repositorio como fuente de verdad y se reconcilió
el informe y el issue maestro contra él.

**Qué haría distinto.**
- Usar un solo archivo de contexto, corto, con las decisiones y el estado.
- Limitar el tiempo que se le dedica y no actualizarlo si no cambia lo que se hace después.
- Escribir menos documentación de apoyo y más código con pruebas, y documentar al terminar cada
  historia.

## 4. Otros problemas detectados al revisar el repositorio

- **Documentación desactualizada.** `PENDIENTES.md` no refleja el estado real. `Decision_Generacion_De_Datos.md`
  dice 100 003 usuarios y el seed crea 100 004. El informe describía el uso de `AbortController`,
  pero el código ignora las respuestas viejas con una variable `vigente`.
- **Archivos que faltan.** No hay `README.md`, ni contrato de la API (`docs/API.md`), ni tabla de
  trazabilidad (`docs/TRAZABILIDAD.md`).
- **Pruebas incompletas.** Las pruebas de Django usan SQLite y no PostgreSQL, así que la reserva
  de la última porción (RN-14) no se probó con dos compras simultáneas. Las pruebas de Flask
  firman el token a mano y no lo piden a Django. Los tiempos con 100 000 registros no se midieron.
- **Ingreso con Google y GitHub.** Está probado de forma automática, pero no en el navegador ni
  en producción.

**Qué haría distinto.** Revisar el estado real del repositorio al terminar cada historia y
corregir la documentación en ese mismo momento, en lugar de dejarlo para el final.

## Lecciones

1. Un plan con fechas, aunque sea simple, habría evitado concentrar todo en tres días.
2. Cubrir primero el mínimo de cada requisito, y recién después profundizar.
3. Documentar poco, pero al día y sin duplicar.
4. Empezar el despliegue temprano.
