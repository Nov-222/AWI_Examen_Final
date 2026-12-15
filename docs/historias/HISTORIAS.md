# Historias de usuario

Sistema de pedidos para recoger de un restaurante pequeño. Son 20 historias. Las reglas RN-xx
están en `REGLAS.md`. En el origen, "Relacionada con" indica una deducción a partir de esa
respuesta. E1, E2 y E3 son las entrevistas 1, 2 y 3.

El administrador tiene asignados los roles Cliente, Cocina y Finanzas, así que no se repiten
sus historias para él.

## Criterios comunes (CC)

Se aplican a toda historia con una vista o con un endpoint. No se repiten en cada una.

- **CC-1:** la vista muestra cargando, sin resultados y error con un botón para reintentar.
  Nunca queda en blanco.
- **CC-2:** las listas se paginan, filtran y ordenan en el servidor. Si el filtro cambia varias
  veces seguidas, se muestra el resultado del último.
- **CC-3:** cada endpoint valida el token y el rol, y la propiedad del recurso cuando
  corresponde. Sin token válido responde 401; con un rol sin permiso, 403.
- **CC-4:** los formularios indican el error antes de enviar y conservan lo escrito si el
  servidor rechaza la petición.
- **CC-5:** lo que cambia en una vista se ve en las demás sin recargar la página.
- **CC-6:** se puede usar desde el celular y solo con el teclado.

---

## Acceso y cuenta

### HU-01: Ingresar al sistema

- **Rol:** Cliente, Cocina, Finanzas o Administrador
- **Necesito:** ingresar con correo y contraseña, con Google o con GitHub
- **Para:** usar un solo inicio de sesión, válido en Django y en Flask, y ver las vistas de mi rol
- **Origen:** Relacionada con E1: P11 y E3: P2. Requisito 1 del enunciado
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Los tres métodos entregan el mismo tipo de token, válido en Django y en Flask.
- [ ] Credenciales incorrectas o usuario inactivo devuelven 401 con un mensaje claro.
- [ ] Con Google o GitHub, si el correo verificado ya existe, la cuenta se vincula en `identidad` y no se crea otro usuario.
- [ ] Al ingresar se muestran solo las vistas del rol del usuario.
- [ ] Si el token vence, se renueva con el token de refresco sin pedir la clave otra vez.

### HU-02: Registrarse como cliente

- **Rol:** Cliente
- **Necesito:** crear mi cuenta con correo y contraseña, o completar mi teléfono tras entrar por primera vez con Google o GitHub
- **Para:** poder hacer pedidos y que el negocio me identifique al entregarlos
- **Origen:** Relacionada con E1: P2 y P11; E3: P2 y P10
- **Servidor:** Django

**Criterios de aceptación**

- [ ] El registro crea un usuario con el rol `cliente`. Nadie puede elegir otro rol al registrarse.
- [ ] Nombre, apellido paterno, correo y teléfono son obligatorios. Apellido materno y NIT son opcionales.
- [ ] Un correo ya registrado se rechaza con un mensaje claro.
- [ ] Quien entra por primera vez con Google o GitHub debe completar el teléfono antes de usar el sistema.
- [ ] Las cuentas de Cocina, Finanzas y Administrador no se crean aquí (HU-16).

### HU-03: Ver mi cuenta y cerrar sesión

- **Rol:** Cliente, Cocina, Finanzas o Administrador
- **Necesito:** ver mis datos y cerrar sesión
- **Para:** salir sin que quede nada visible del usuario anterior
- **Origen:** Relacionada con E3: P2 y P10
- **Servidor:** Django

**Criterios de aceptación**

- [ ] La vista muestra los datos del usuario y la opción de cerrar sesión en la barra superior.
- [ ] Al cerrar sesión se borran el token, el estado y la caché de la aplicación, y se invalida el token de refresco.
- [ ] Al volver a ingresar con otro rol no queda nada del usuario anterior.
- [ ] Una ruta protegida sin sesión válida lleva al inicio de sesión.

---

## Cliente

### HU-04: Ver el menú

- **Rol:** Cliente
- **Necesito:** ver los platos con su precio y cuántas porciones quedan hoy
- **Para:** elegir desde la web, sin depender de los estados de WhatsApp
- **Origen:** E1: P2, P4 y P11; E2: P6 y P9
- **Reglas:** RN-04, RN-13
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Muestra los platos con nombre, descripción, precio y porciones disponibles del día.
- [ ] Un plato deshabilitado se ve como no disponible y no se puede agregar al carrito (RN-04).
- [ ] Con el local cerrado, el cliente solo ve los platos y no puede agregar ni pedir (RN-13).
- [ ] Un cambio de habilitación o de estado del local se refleja sin recargar.

### HU-05: Armar el carrito

- **Rol:** Cliente
- **Necesito:** agregar y quitar platos, escribir modificaciones y elegir la hora de recojo
- **Para:** preparar un pedido con lo que quiero, antes de confirmarlo
- **Origen:** E1: P2; E2: P7; E3: P8
- **Reglas:** RN-01, RN-05
- **Servidor:** el carrito vive en React y no reserva porciones

**Criterios de aceptación**

- [ ] Agregar o quitar un plato actualiza la cantidad y el total, que se calcula en el momento y no se guarda.
- [ ] Avisa si la cantidad supera las porciones disponibles y si supera el máximo de platos por pedido.
- [ ] Las modificaciones se escriben aquí, en un solo texto (RN-01).
- [ ] La hora de recojo propuesta es al menos 30 minutos después de la hora actual (RN-05).
- [ ] El carrito conserva su contenido si el servidor rechaza la compra.

### HU-06: Finalizar la compra

- **Rol:** Cliente
- **Necesito:** confirmar mi pedido y pagarlo
- **Para:** que el restaurante lo prepare y yo lo recoja
- **Origen:** E1: P4, P5, P8 y P9; E2: P2, P8 y P10; E3: P8 y P9. Relacionada con E1: P12 (RN-02)
- **Reglas:** RN-02, RN-04, RN-05, RN-13, RN-14
- **Servidor:** Django

**Criterios de aceptación**

- [ ] El servidor rechaza el pedido si el local está cerrado (RN-13), si un plato está deshabilitado (RN-04), si supera el máximo de platos (RN-02), si la hora de recojo es anterior a 30 minutos (RN-05) o si faltan porciones (RN-14).
- [ ] Cada rechazo responde 422 con el código de la regla y un mensaje que lo explica.
- [ ] Al aceptarlo, el pedido queda en `pendiente` y pagado. El pago QR es simulado.
- [ ] Cada línea guarda el `precio_unitario` vigente al comprar.
- [ ] Las porciones se reservan en la misma transacción que crea el pedido. Si un plato falla, no queda nada reservado.
- [ ] Al terminar, el cliente va a su historial. Si fue rechazado, conserva el carrito.

### HU-07: Ver mi historial de compras

- **Rol:** Cliente
- **Necesito:** ver mis pedidos y el estado de cada uno
- **Para:** hacer seguimiento sin preguntar por WhatsApp
- **Origen:** Relacionada con E1: P11; E3: P2
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Lista solo los pedidos del cliente autenticado.
- [ ] Consultar un pedido ajeno devuelve 403.
- [ ] Muestra el estado de cada pedido y lo actualiza sin recargar.
- [ ] Cada pedido muestra sus platos, modificaciones, hora de recojo y total.

---

## Cocina

### HU-08: Ver los pedidos en cocina

- **Rol:** Cocina
- **Necesito:** ver los pedidos en cuatro columnas y abrir el detalle de cada uno
- **Para:** organizar la preparación sin olvidar las modificaciones
- **Origen:** E1: P3; E2: P1 y P3; E3: P1 y P2
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Las columnas son Pendiente, En preparación, Preparado y Finalizados (recogido y no recogido).
- [ ] Al abrir un pedido se ve el cliente, su teléfono, los platos, las modificaciones, el total y el estado.
- [ ] Los pedidos con modificaciones se distinguen en la columna.
- [ ] Un pedido nuevo aparece sin recargar la página.

### HU-09: Cambiar el estado de un pedido

- **Rol:** Cocina
- **Necesito:** avanzar un pedido de estado
- **Para:** que el tablero y el cliente sepan en qué punto está
- **Origen:** E2: P1, P3 y P5; E3: P1 y P2
- **Reglas:** RN-01, RN-10, RN-16
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Permite `pendiente` a `en_preparacion`, a `preparado` y a `recogido`. Cualquier otra transición responde 422.
- [ ] Al pasar a `en_preparacion`, si ya hay más de 6 platos en preparación, avisa sin bloquear (RN-16).
- [ ] Un pedido `recogido` no se puede modificar (RN-10). Solo admite el reembolso de HU-19.
- [ ] No se pueden cambiar las modificaciones de un pedido ya enviado (RN-01).
- [ ] Cada cambio de estado queda en la auditoría con quién lo hizo y cuándo.

### HU-10: Abrir y cerrar el local

- **Rol:** Cocina
- **Necesito:** abrir y cerrar el local
- **Para:** controlar la atención del día y terminar la jornada
- **Origen:** E1: P4 y P8; E3: P5. Relacionada con E2: P9
- **Reglas:** RN-07, RN-08, RN-09, RN-13
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Solo Cocina o Administrador abren o cierran el local. Otros roles reciben 403.
- [ ] No se puede cerrar con pedidos en `pendiente` o `en_preparacion`. Responde 422 e indica cuántos hay (RN-07).
- [ ] El cierre es manual. Al cerrar, los pedidos en `preparado` pasan a `no_recogido` en la misma transacción (RN-08).
- [ ] Al abrir, se muestran los platos deshabilitados y siguen así hasta que se confirme su habilitación (RN-09).
- [ ] La auditoría registra a quien abrió o cerró.
- [ ] Con el local cerrado no se aceptan pedidos nuevos (RN-13).

### HU-11: Habilitar y deshabilitar platos

- **Rol:** Cocina
- **Necesito:** habilitar o deshabilitar un plato en cualquier momento
- **Para:** que nadie pida un plato agotado
- **Origen:** E2: P6 y P9
- **Reglas:** RN-03, RN-04
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Solo Cocina o Administrador cambian el estado de un plato (RN-03). Otros roles reciben 403.
- [ ] Un plato deshabilitado no se puede pedir en pedidos nuevos (RN-04).
- [ ] Los pedidos ya confirmados que lo incluyen continúan sin cambios (RN-04).
- [ ] El cambio se ve en el menú de los clientes sin recargar.

### HU-12: Registrar las porciones del día

- **Rol:** Cocina
- **Necesito:** registrar cuántas porciones de cada plato habrá hoy
- **Para:** que nadie pida más de lo que se puede preparar
- **Origen:** Relacionada con E1: P7; E2: P2, P6 y P8
- **Reglas:** RN-14, RN-15
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Solo se pueden registrar o cambiar con el local cerrado. Con el local abierto responde 422 (RN-15).
- [ ] Hay una sola fila por plato y fecha.
- [ ] Las porciones totales no pueden ser menores que las ya reservadas.
- [ ] Las porciones disponibles son las totales menos las reservadas, y de ellas depende el rechazo de HU-06 (RN-14).

---

## Finanzas

### HU-13: Ver el historial general

- **Rol:** Finanzas
- **Necesito:** ver todos los pedidos y filtrarlos por fecha o rango de fechas
- **Para:** revisar las ventas sin sumar tickets a mano
- **Origen:** Relacionada con E1: P8 y P13
- **Servidor:** Flask

**Criterios de aceptación**

- [ ] Lista los pedidos con fecha, cliente, total y estado, con paginación, filtros y orden en el servidor.
- [ ] Permite filtrar por una fecha o por un rango.
- [ ] Solo lee: no puede modificar pedidos.
- [ ] Solo Finanzas y Administrador acceden. Otros roles reciben 403.

### HU-14: Ver la última jornada

- **Rol:** Finanzas
- **Necesito:** ver los pedidos, la ganancia total y los platos más vendidos de la última jornada
- **Para:** cerrar el día y comprobar que lo vendido coincide con los ingresos
- **Origen:** E1: P8 y P13
- **Servidor:** Flask

**Criterios de aceptación**

- [ ] Muestra los pedidos del día, la ganancia total y los platos más vendidos. El cálculo es el de `ARTEFACTO.md`, sección 6.
- [ ] Un pedido `no_recogido` cuenta como ingreso. Uno `reembolsado` no cuenta, y un reembolso parcial descuenta su monto.
- [ ] Los platos más vendidos se muestran en un gráfico de torta, y a su lado cuadros con el color y la cantidad de cada plato.
- [ ] Con el local cerrado, permite elegir una fecha anterior, por ejemplo un viernes o un sábado.

---

## Administrador

### HU-15: Cambiar entre roles

- **Rol:** Administrador
- **Necesito:** cambiar entre mis vistas de administración y las de Cliente, Cocina y Finanzas
- **Para:** hacer todas las funciones del restaurante con una sola cuenta
- **Origen:** Relacionada con E1: P2, P8 y P9
- **Servidor:** Django emite los roles en el token; React muestra el selector

**Criterios de aceptación**

- [ ] Una segunda barra permite cambiar de rol, y dentro de cada rol se usa su barra de vistas.
- [ ] El token trae la lista de roles del administrador.
- [ ] Cada servidor sigue validando el rol en cada endpoint. Ocultar una opción no es autorización.
- [ ] Un usuario sin el rol de administrador no ve el selector, y los endpoints de administración le responden 403.

### HU-16: Gestionar usuarios y roles

- **Rol:** Administrador
- **Necesito:** crear cuentas de Cocina y Finanzas, asignar roles y activar o desactivar usuarios
- **Para:** controlar quién usa cada función del sistema
- **Origen:** Relacionada con E1: P9
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Crea cuentas con rol `cocina`, `finanzas` o `administrador` y permite asignar varios roles a una persona.
- [ ] Desactivar un usuario no lo elimina: conserva sus pedidos y su historial. Un usuario inactivo no puede ingresar.
- [ ] La lista de usuarios se pagina, filtra y ordena en el servidor.
- [ ] Solo el administrador accede. Otros roles reciben 403.

### HU-17: Gestionar menú y configuración

- **Rol:** Administrador
- **Necesito:** crear y editar platos, cambiar precios y definir el máximo de platos por pedido
- **Para:** ajustar la oferta según los costos y el flujo del negocio, sin cambiar código
- **Origen:** E1: P9. Relacionada con E1: P12
- **Reglas:** RN-02
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Permite crear y editar platos con nombre, descripción y precio.
- [ ] Cambiar un precio no altera el `precio_unitario` de los pedidos ya hechos.
- [ ] El máximo de platos por pedido se define en un solo lugar (`configuracion`) y se aplica de inmediato en HU-06 (RN-02).
- [ ] Solo el administrador accede. Otros roles reciben 403.

### HU-18: Ver las métricas

- **Rol:** Administrador
- **Necesito:** ver los ingresos, los platos vendidos y cuál es el más y el menos vendido
- **Para:** evaluar el desempeño del negocio y la demanda de cada plato
- **Origen:** E1: P13
- **Servidor:** Flask

**Criterios de aceptación**

- [ ] Muestra ingresos, total de platos vendidos, y el plato más y el menos vendido, según los cálculos de `ARTEFACTO.md`, sección 6.
- [ ] Permite filtrar por fecha o rango de fechas en el servidor.
- [ ] Solo lee. Solo el administrador accede.

### HU-19: Registrar un reembolso

- **Rol:** Administrador
- **Necesito:** registrar un reembolso total o parcial de un pedido, con su motivo y su monto
- **Para:** resolver los reclamos que el cliente me plantea directamente
- **Origen:** E1: P6 y P14; E3: P4 y P7
- **Reglas:** RN-10, RN-11
- **Servidor:** Django

**Criterios de aceptación**

- [ ] Solo el administrador puede reembolsar. Otros roles reciben 403.
- [ ] Se puede reembolsar un pedido `preparado`, `recogido` o `no_recogido`. Cualquier otro estado responde 422 (RN-11).
- [ ] El motivo y el monto son obligatorios. El monto es mayor que cero y no supera el total del pedido.
- [ ] Un reembolso total pasa el pedido a `reembolsado`. Un reembolso parcial de un pedido `recogido` lo deja en `recogido` (RN-10).
- [ ] El reembolso queda en la auditoría con quién, cuándo, motivo y monto.
- [ ] El pago es simulado: el sistema registra el reembolso y la devolución del dinero ocurre fuera de él.

### HU-20: Consultar la auditoría

- **Rol:** Administrador
- **Necesito:** ver quién hizo cada cambio, cuándo y por qué
- **Para:** tener constancia de los cambios de estado, cierres y reembolsos
- **Origen:** E1: P14; E3: P4 y P7
- **Servidor:** Flask

**Criterios de aceptación**

- [ ] Lista los registros con usuario, pedido, acción, motivo, monto y fecha, con paginación, filtros y orden en el servidor.
- [ ] Permite filtrar por usuario, acción y rango de fechas.
- [ ] Solo lee. Solo el administrador accede.