# Sistema de pedidos para un restaurante

Aplicación web para recibir, preparar y controlar pedidos para recoger, pensada para un
equipo pequeño que hoy trabaja con WhatsApp y papel.

## Contenido

1. [Introducción](#1-introducción)
2. [Problema](#2-problema)
3. [Solución propuesta](#3-solución-propuesta)
4. [Acceso al sistema](#4-acceso-al-sistema)
5. [Roles y vistas](#5-roles-y-vistas)
6. [Comportamiento común](#6-comportamiento-común)
7. [Alcance](#7-alcance)
8. [Tecnologías](#8-tecnologías)
9. [Arquitectura](#9-arquitectura)
10. [Documentación](#10-documentación)

## 1. Introducción

Este proyecto propone una aplicación web para gestionar los pedidos de un restaurante
pequeño. Al tratarse de un equipo reducido, cada integrante cumple varias funciones:
recibir pedidos, cocinar, comprar insumos, entregar, cobrar y registrar las ganancias.

Los requisitos se obtienen de entrevistas con la administradora, la cocinera y el ayudante
del negocio.

## 2. Problema

Los clientes ven el menú en los estados y grupos de WhatsApp, y envían sus pedidos por el
mismo medio. Luego el pedido se anota en un ticket y la cocina usa fichas de colores para
representar cada plato. Esta forma de trabajo genera varias dificultades:

- Es necesario revisar cada conversación para atender los pedidos.
- A veces se olvidan las modificaciones que pide el cliente.
- Algunos clientes no se enteran a tiempo de que un plato se acabó.
- Las ventas y los ingresos se calculan a mano.

## 3. Solución propuesta

Una aplicación donde el cliente hace su pedido, la cocina lo atiende y el negocio controla
sus ventas. El objetivo es reducir la carga de atención por WhatsApp y disminuir los
errores en la gestión de pedidos.

```mermaid
flowchart LR
    A[Cliente finaliza<br>la compra] --> B[Pendiente]
    B --> C[En preparación]
    C --> D[Preparado]
    D --> E[Recogido]
    D --> F[No recogido]
```

El administrador puede reembolsar un pedido en los casos indicados en las
[máquinas de estados](docs/diagramas/maquina-estados/Maquina_de_Estados.md).

## 4. Acceso al sistema

Existe una sola pantalla de inicio de sesión. Se puede ingresar con usuario y contraseña,
Google o GitHub, y el sistema muestra las vistas que corresponden al rol.

Solo los clientes pueden crear su propia cuenta. Si ingresan con Google o GitHub, completan
su perfil con el teléfono antes de usar el sistema. Las cuentas de Cocina, Finanzas y
Administrador las crea el administrador.

## 5. Roles y vistas
Los roles del sistema describen funciones, no cargos. En un restaurante pequeño una misma
persona cumple varias, y "ayudante" no es un rol: quien apoya lleva el ticket a la cocina o
entrega los pedidos, y eso lo hace el rol Cocina.

| Rol | Qué puede hacer | Entrevista de origen | Quién lo ejerce hoy |
|---|---|---|---|
| Cliente | Ver el menú, armar su carrito, indicar modificaciones y hora de recojo, finalizar la compra y ver su historial. Con el local cerrado solo ve los platos | Entrevista 1: P2, P4 y P11; Entrevista 2: P7; Entrevista 3: P8 | Los clientes, hoy por WhatsApp |
| Cocina | Ver los pedidos y su detalle, cambiar su estado hasta entregarlos, abrir y cerrar el local, habilitar y deshabilitar platos y registrar las porciones del día | Entrevista 2: P1, P3 y P9; Entrevista 1: P4; Entrevista 3: P1 y P2 | Verónica, y Aaron cuando lleva tickets o entrega |
| Finanzas | Consultar el historial de pedidos con filtros por fecha y la última jornada, con sus ganancias y platos más vendidos | Relacionada con Entrevista 1: P8 y P13 | Nancy |
| Administrador | Gestionar usuarios y roles, el menú, los precios y el máximo de platos por pedido; ver métricas y auditoría; registrar reembolsos. Además tiene asignados los otros tres roles | Entrevista 1: P9, P13 y P14; relacionada con P12; Entrevista 3: P4 y P7 | Nancy |

La separación de Finanzas es una deducción: nadie del negocio la ejerce de forma exclusiva,
pero permite que una persona vea las cuentas sin cambiar pedidos.

Cada rol navega entre sus vistas con una barra superior, que incluye la opción de ver la
cuenta y cerrar sesión.

### 5.1 Cliente

| Vista | Funciones | Origen |
|---|---|---|
| Menú | Ver los platos, agregarlos al carrito o quitarlos | Entrevista 1: P2 y P11 |
| Carrito | Revisar los platos, escribir modificaciones, elegir la hora de recojo, ver el total y finalizar la compra | Entrevista 2: P7; Entrevista 3: P8 |
| Historial de compras | Ver sus propios pedidos y el estado de cada uno | Relacionada con Entrevista 1: P11 |
| Mi cuenta | Ver sus datos y cerrar sesión | Relacionada con Entrevista 3: P2 |

El pago por QR (Entrevista 1: P5) es simulado: al finalizar la compra, el pedido queda
registrado como pagado y el cliente pasa al historial, donde aparece como "Pendiente".

Cuando el local está cerrado, el cliente solo puede ver los platos (Entrevista 1: P4).

### 5.2 Cocina

| Vista | Funciones | Origen |
|---|---|---|
| Pedidos | Ver los pedidos en cuatro columnas: Pendiente, En preparación, Preparado y Finalizados (Recogido y No recogido). Cambiar su estado | Entrevista 2: P1 y P3 |
| Local y platos | Abrir y cerrar el local; habilitar y deshabilitar platos | Entrevista 1: P4; Entrevista 2: P9 |
| Disponibilidad | Registrar las porciones de cada plato para el día, solo con el local cerrado | Entrevista 2: P2; relacionada con Entrevista 1: P7 |

Al seleccionar un pedido se muestra su detalle: cliente, teléfono, platos, modificaciones,
total y estado.

### 5.3 Finanzas

| Vista | Funciones | Origen |
|---|---|---|
| Historial general | Ver todos los pedidos y filtrarlos por fecha o rango de fechas | Entrevista 1: P13 |
| Última jornada | Ver los pedidos, la ganancia total y los platos más vendidos de la última apertura | Entrevista 1: P8 y P13 |

La vista **Última jornada** muestra los platos más vendidos en un gráfico de torta y, al
lado, una leyenda con el color y la cantidad de cada plato. Cuando el local está cerrado,
permite elegir una fecha anterior, por ejemplo un viernes o un sábado, para ver esa
jornada.

### 5.4 Administrador

El administrador tiene además asignados los roles de Cliente, Cocina y Finanzas. Una
segunda barra le permite cambiar de rol, y dentro de cada uno usa la barra de ese rol.

Sus vistas propias son:

| Vista | Funciones | Origen |
|---|---|---|
| Usuarios y roles | Crear cuentas de Cocina y Finanzas, asignar roles y deshabilitar usuarios | Relacionada con Entrevista 1: P9 |
| Menú y configuración | Crear y editar platos, cambiar precios y definir el máximo de platos por pedido | Entrevista 1: P9; relacionada con P12 |
| Métricas | Ver ingresos, cantidad de platos vendidos, y el más y el menos vendido | Entrevista 1: P13 |
| Auditoría | Ver quién hizo cada cambio, cuándo y por qué; registrar reembolsos totales o parciales | Entrevista 1: P14; Entrevista 3: P4 y P7 |

## 6. Comportamiento común

- Las listas se paginan, filtran y ordenan en el servidor.
- Toda vista indica si está cargando, si no hay resultados o si ocurrió un error, y
  permite reintentar.
- Los cambios se reflejan en las demás vistas sin recargar la página.
- Los formularios muestran los errores antes de enviar y conservan lo escrito.
- El sistema se puede usar desde el celular y solo con el teclado.
- Al cerrar sesión no queda visible información del usuario anterior.
- Cada servidor valida el rol en cada operación; ocultar un botón no es suficiente.

## 7. Alcance

El sistema se centra en pedidos para recoger. El envío por Yango es un servicio aparte,
que el cliente paga directamente.

### Mejoras a futuro

- Identificar a los clientes habituales y permitirles pagar en efectivo.
- Integrar un pago QR real.

## 8. Tecnologías

| Parte | Tecnología |
|---|---|
| Interfaz | React |
| Servidores | Django y Flask |
| Base de datos | PostgreSQL |
| Ejecución | Docker Compose |

### Reparto entre Django y Flask

Django ejecuta el negocio y Flask lo analiza.

| Vista o función | Servidor |
|---|---|
| Inicio de sesión, registro y emisión del token | Django |
| Cliente: menú, carrito, historial de compras y cuenta | Django |
| Cocina: pedidos, local, platos y disponibilidad | Django |
| Administrador: usuarios, menú y configuración | Django |
| Administrador: registro de reembolsos | Django |
| Finanzas: historial general y última jornada | Flask |
| Administrador: métricas y consulta de auditoría | Flask |

- **Django** modifica los datos y aplica las reglas de negocio, cada una en un solo lugar.
- **Flask** solo lee: filtra, agrupa y calcula ingresos y platos más vendidos.
- Ambos usan la misma base de datos y el mismo token. Django lo emite; Flask lo verifica y
  comprueba el rol.

## 9. Arquitectura

![Diagrama de componentes](docs/diagramas/diagramas-componentes/Diagrama_De_Componentes.png)

El sistema tiene una interfaz en React, dos servidores y una sola base de datos. Django y
Flask se organizan en las mismas tres capas:

| Capa | Responsabilidad |
|---|---|
| Rutas | Reciben la petición, verifican token y rol, validan el formato y responden |
| Servicios | Aplican las reglas, comprueban a quién pertenece cada recurso y manejan las transacciones |
| Repositorios | Consultan y guardan los datos, con paginación, filtros y orden |

- Django lee y escribe en la base de datos; Flask usa un usuario de solo lectura.
- Las reglas de negocio están en un módulo de Django, con pruebas automáticas.
- Docker Compose levantará Nginx, React, Django, Flask y PostgreSQL con un solo comando, y
  otro comando cargará los datos.

El detalle está en el [diagrama de componentes](docs/diagramas/diagramas-componentes/Diagrama_De_Componentes.md).

### Autenticación

![Flujo de autenticación](docs/diagramas/flujo-autenticacion/Diagrama_De_Autenticacion.png)

Se puede ingresar con usuario y contraseña, Google o GitHub. En los tres casos Django
emite el mismo tipo de token, que Django y Flask verifican junto con el rol en cada
petición. El detalle está en el
[flujo de autenticación](docs/diagramas/flujo-autenticacion/Diagrama_De_Autenticacion.md).

### Despliegue

![Diagrama de despliegue](docs/diagramas/despliegue/Diagrama_De_Despliegue.png)

El sistema se despliega en AWS EC2 con Docker Compose. Nginx es la única entrada, atiende
HTTPS y reparte las peticiones entre `elcortijo`, `elcortijoadmin`, `elcortijodjango` y
`elcortijoflask`, todos en `chickenkiller.com`. El servidor solo puede permanecer encendido
3 horas por sesión. El detalle está en el
[diagrama de despliegue](docs/diagramas/despliegue/Diagrama_De_Despliegue.md).

### Base de datos y datos de prueba

El sistema usa una sola base de datos PostgreSQL, que se crea con scripts SQL y se carga con un
script reproducible. La base tiene dos usuarios de conexión: uno para Django, que lee y escribe,
y otro para Flask, que solo puede leer. Así, aunque Flask tuviera un error, no podría modificar
pedidos, precios ni auditoría.

Los datos fijos (los 4 roles, los 8 platos con su precio y la configuración inicial) se cargan al
crear la base. Para comprobar el rendimiento se genera un volumen de prueba: 100 003 usuarios,
100 000 pedidos, unas 165 000 líneas de pedido y unas 308 000 filas de auditoría, repartidos en
3 años de operación simulada. Las tablas pequeñas, como `rol`, `plato`, `configuracion`,
`identidad` y `disponibilidad_diaria`, no llegan a 100 000 filas por su propia naturaleza.

Las razones de cada cifra, las alternativas descartadas y la forma de reproducir la carga están en
[Decisión: generación de datos](docs/decisiones/Decision_Generacion_De_Datos.md). El modelo está en
[Base de datos](docs/diagramas/base-de-datos/Base_de_Datos.md).

## 10. Documentación

- [Reglas de negocio](REGLAS.md)
- [Diagrama de componentes](docs/diagramas/diagramas-componentes/Diagrama_De_Componentes.md)
- [Flujo de autenticación](docs/diagramas/flujo-autenticacion/Diagrama_De_Autenticacion.md)
- [Diagrama de despliegue](docs/diagramas/despliegue/Diagrama_De_Despliegue.md)
- [Modelo de datos](docs/diagramas/base-de-datos/Base_de_Datos.md)
- [Máquinas de estados](docs/diagramas/maquina-estados/Maquina_de_Estados.md)
- [Personas entrevistadas](docs/entrevistas/encuestados.md)
- [Preguntas](docs/entrevistas/preguntas.md)
- [Respuestas](docs/entrevistas/respuestas.md)
- [Evidencias](docs/entrevistas/muestras.md)
- [Decisión: reparto entre Django y Flask](docs/decisiones/Decision_Django_Flask.md)
- [Decisión: autenticación compartida](docs/decisiones/Decision_Autenticacion.md)
- [Decisión: generación de datos de volumen](docs/decisiones/Decision_Generacion_De_Datos.md)