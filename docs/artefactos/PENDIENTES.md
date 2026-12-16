# Pendientes del proyecto

Estado al 2026-12-16. Regla: cuando un ítem se cumple, se borra de este archivo.
La documentación pendiente está en `ARTEFACTO_2.md`, sección 6. El código se sigue con `ARTEFACTO.md`.

## 1. Plan de desarrollo

Hecho: HU-00 a HU-07. En curso: HU-08 (escrita, sin probar).

- [ ] **HU-08:** ejecutar `test_cocina.py` en Docker y probarla como cocina y como cliente (403)
- [ ] **HU-12:** porciones del día (RN-14, RN-15). Sin esto no hay porciones de hoy: el seed termina el 2026-12-14 y el menú muestra todo agotado
- [ ] **HU-10:** abrir y cerrar el local (RN-07, 08, 09, 13). Sin esto el local sigue cerrado y no se puede comprar
- [ ] **HU-11:** habilitar y deshabilitar platos (RN-03, RN-04)
- [ ] **HU-09:** cambiar el estado de un pedido (RN-01, 10, 16)
- [ ] **HU-13:** historial general. Crea el servicio Flask: capas, verificación del token, usuario de solo lectura, servicio en el compose
- [ ] **HU-18:** métricas (Flask)

Fuera del plan por ahora: HU-14, HU-15, HU-16, HU-17, HU-19 y HU-20.

**Riesgo del plan.** Al terminar HU-09 a HU-13 y HU-18 quedan implementadas 13 de las 14 reglas (falta RN-11, de HU-19), así que el requisito 4 se cumple. Pero el requisito 7 pide **3 vistas de administración propias** y el plan deja una (métricas). Para llegar a tres, la opción más barata es HU-16 (usuarios y roles) y HU-17 (menú y configuración): son de Django y no necesitan Flask. Decidir antes de empezar el despliegue.

## 2. Requisitos que aún no se cumplen

| # | Requisito | Qué falta | Se cumple con |
|---|---|---|---|
| 1 | Autenticación única | Probar Google y GitHub en navegador; que Flask verifique el mismo token | Prueba manual; HU-13 |
| 2 | Autorización en los dos backends | Flask con roles y propiedad | HU-13 |
| 3 | 4 roles con vistas propias | Vistas de finanzas y administrador; comprobar que un rol no entra a las de otro | HU-13, HU-18 y las del panel |
| 4 | Más de 10 reglas | RN-03, 07, 08, 09, 10, 11, 15 y 16 | HU-09 a HU-12 (RN-11 con HU-19) |
| 6 | Listas en el servidor | Listas de Flask y del panel | HU-13, HU-18 |
| 7 | Panel con 3 vistas | Ninguna hecha | Ver el riesgo de la sección 1 |
| 8 | Capas en Flask | Crear Flask | HU-13 |
| 9 | Un comando levanta los tres servicios | Servicio `backend_flask` en el compose | HU-13 |
| 10 | Jornada completa | Sección 4 de este archivo | Prueba vista por vista |
| 11 | Todo desplegado | Sección 5 de este archivo | Despliegue |

## 3. Correcciones y pruebas sobre lo construido

- [ ] Borrar `paginas/pedido/PedidoConfirmado.jsx` y su ruta en `pedidoRutas.jsx` (sin uso)
- [ ] Unificar los acentos de los mensajes de error en `errores.py` (HU-01 sin acentos, HU-02 con acentos)
- [ ] Comentarios `RN-xx` en las 6 reglas ya hechas: revisar con `grep -rn "RN-" backend_django db frontend/src`
- [ ] **RN-14 contra PostgreSQL:** prueba de la reserva atómica con dos compras simultáneas por la última porción. Las pruebas actuales usan SQLite
- [ ] Prueba de "una regla cambia en un solo lugar": cambiar `MINUTOS_MINIMOS_RECOJO` o `max_platos_pedido` y ver el efecto
- [ ] Un token emitido por Django aceptado por Flask, y uno sin rol rechazado con 403
- [ ] Guardar las pruebas del frontend que hoy son temporales, o dejar escrito que no existen
- [ ] Medir con `EXPLAIN ANALYZE` las consultas principales (historial por cliente, tablero de cocina, historial general) y guardar los tiempos
- [ ] Revisar que todas las listas tengan límite de `page_size`

## 4. Requisito 10, vista por vista

Comprobar en cada vista a medida que se termina.

| Punto del enunciado | Cómo comprobarlo |
|---|---|
| Nunca una pantalla en blanco: cargando, sin resultados, error y reintento | Con `docker compose stop backend_django`, abrir cada vista: debe mostrar el error y un botón para reintentar |
| Responde igual de rápido al final del día | Los temporizadores de 5 segundos se cancelan al salir de la vista y no se acumulan peticiones; abrir una vista 200 veces y comparar tiempos |
| Si cambia un filtro varias veces, ve el último | Cancelar la petición anterior (`AbortController`) o ignorar respuestas viejas; probar con red lenta en el navegador |
| Lo que cambia en una vista aparece en las demás | Hoy es un refresco cada 5 segundos; comprobar entre cliente y cocina |
| Al cerrar sesión no queda nada del anterior | Ya recarga la página; comprobar que el carrito y otros datos no queden en `sessionStorage` |
| Formularios: errores antes de enviar y no perder lo escrito | Probar Registro, Completar perfil y Carrito con datos inválidos y con un rechazo del servidor |
| Celular y solo teclado | Ventana angosta; recorrer cada vista con Tab y Enter, incluido el panel lateral de cocina |

## 5. Despliegue (requisito 11)

**Decisiones por tomar**

- [ ] **Subdominios.** El enunciado pide uno por parte: React, panel de administración, Django y Flask. Recomendación: un nginx de entrada con cuatro bloques de servidor.
  - `elcortijo`: React, con `/api` hacia Django y `/servicios` hacia Flask (un solo origen, sin CORS)
  - `elcortijoadmin`: el panel de administración (la misma aplicación de React por su ruta de administración, o una compilación aparte)
  - `elcortijodjango` y `elcortijoflask`: acceso directo a cada backend
- [ ] **Dirección de retorno de OAuth en producción:** con lo anterior, `https://elcortijo.chickenkiller.com/api/auth/oauth/<proveedor>/callback`

**Tareas**

- [ ] Instancia EC2 de al menos 2 GB de memoria, con IP elástica
- [ ] FreeDNS: los cuatro subdominios apuntan a la misma IP (antes dos tenían IP distintas)
- [ ] Pedir pronto el certificado HTTPS (límite de Let's Encrypt en `chickenkiller.com`); un solo certificado para todos los subdominios
- [ ] Nginx de entrada con redirección de 80 a 443
- [ ] Compose del servidor: `WEB_PORT`, base sin puerto público (quitar `5433:5432`), `restart: unless-stopped`
- [ ] `.env` del servidor con claves nuevas, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS` con los cuatro dominios, `BACKEND_PUBLIC_URL` y `FRONTEND_URL` con `https://`
- [ ] Grupo de seguridad con solo los puertos 22, 80 y 443
- [ ] Aplicaciones OAuth de producción: una aplicación nueva de GitHub y la dirección nueva en Google; en Google, pasar a "En producción" si debe entrar cualquiera
- [ ] Probar los tres métodos de ingreso en el servidor
- [ ] Anotar cómo aplicar cambios de esquema sin borrar los datos
- [ ] Tener en el servidor datos del día: porciones registradas y el local abierto

## 6. Antes de la defensa

- [ ] Encender el servidor con tiempo, por el límite de 3 horas
- [ ] Rotar todas las claves que se compartieron durante el desarrollo (OAuth, JWT, Django y base de datos)
- [ ] Ensayar la explicación de cada regla, diagrama y decisión
- [ ] Preparar respuestas para las preguntas probables: por qué el reparto Django y Flask, por qué dos usuarios de base de datos, cómo se valida el mismo token en ambos, por qué el refresco en `sessionStorage`, cómo se evita vender la última porción dos veces
- [ ] Una cuenta por rol lista, con su clave anotada (cuentas en la sección 2 de `ARTEFACTO.md`)
