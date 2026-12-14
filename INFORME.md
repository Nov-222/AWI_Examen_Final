# Sistema de pedidos para un restaurante

## Introducción

Este proyecto propone una aplicación web para gestionar los pedidos de un
restaurante pequeño que actualmente trabaja con WhatsApp y registros en papel.
Al tratarse de un equipo reducido, cada integrante cumple varias funciones:
recibir pedidos, cocinar, comprar insumos, entregar, cobrar y registrar las
ganancias.

## Problema

Los clientes ven el menú en los estados y grupos de WhatsApp, y envían sus
pedidos por el mismo medio. Luego el pedido se anota en un ticket y la cocina
usa fichas de colores para representar cada plato. Esta forma de trabajo genera
varias dificultades:

- Es necesario revisar cada conversación para atender los pedidos.
- A veces se olvidan las modificaciones que pide el cliente.
- Algunos clientes no se enteran a tiempo de que un plato se acabó.
- Las ventas y los ingresos se calculan a mano.

## Solución propuesta

La aplicación tendrá cuatro roles, cada uno con sus propias vistas y permisos:

| Rol | Función principal |
|---|---|
| Cliente | Consultar el menú y hacer pedidos con hora de recojo |
| Cocinero | Atender pedidos y desactivar platos agotados |
| Finanzas | Controlar cobros, ingresos y ventas por plato |
| Administrador | Gestionar usuarios, roles, menú y auditoría |

## Objetivo

Reducir la carga de atención por WhatsApp y disminuir los errores en la gestión
de pedidos.

## Alcance

El sistema se centra en pedidos para recoger. El envío por Yango es un servicio
aparte, que el cliente paga directamente.

## Tecnologías y método

El sistema se desarrollará con React, Django, Flask y PostgreSQL. Los requisitos
se obtienen de entrevistas con la dueña y cocinera, la cocinera y el ayudante
del negocio.