# 🍽️ Sistema de pedidos para un restaurante

> Aplicación web para recibir, preparar y controlar pedidos para recoger,
> pensada para un equipo pequeño que hoy trabaja con WhatsApp y papel.

**Contenido:** [Introducción](#-introducción) · [Problema](#-problema) ·
[Solución](#-solución-propuesta) · [Roles](#-roles-y-permisos) ·
[Alcance](#-alcance) · [Tecnologías](#️-tecnologías-y-método)

---

## 📖 Introducción

Este proyecto propone una aplicación web para gestionar los pedidos de un
restaurante pequeño. Al tratarse de un equipo reducido, cada integrante cumple
varias funciones: recibir pedidos, cocinar, comprar insumos, entregar, cobrar y
registrar las ganancias.

## ❗ Problema

Los clientes ven el menú en los estados y grupos de WhatsApp, y envían sus
pedidos por el mismo medio. Luego el pedido se anota en un ticket y la cocina
usa fichas de colores para representar cada plato. Esta forma de trabajo genera
varias dificultades:

- 💬 Es necesario revisar cada conversación para atender los pedidos.
- 📝 A veces se olvidan las modificaciones que pide el cliente.
- 🚫 Algunos clientes no se enteran a tiempo de que un plato se acabó.
- 🧮 Las ventas y los ingresos se calculan a mano.

## 💡 Solución propuesta

Una aplicación donde el cliente hace su pedido, la cocina lo atiende y el
negocio controla lo que ocurre durante el día.

```mermaid
flowchart LR
    A[🛒 Cliente confirma<br>el pedido] --> B[⏳ Pendiente]
    B --> C[🔥 En proceso]
    C --> D[✅ Preparado]
    D --> E[🛍️ Entregado]
```

**Objetivo:** reducir la carga de atención por WhatsApp y disminuir los errores
en la gestión de pedidos.

## 👥 Roles y permisos

| Rol | Función principal |
|---|---|
| 🧑 **Cliente** | Hacer pedidos y consultar su estado |
| 👩‍🍳 **Cocina** | Atender pedidos y controlar el local |
| 📊 **Finanzas** | Revisar la auditoría y el historial del día |
| 🛠️ **Administrador** | Gestionar usuarios, menú y casos especiales |

### 🧑 Cliente

- Registrarse e iniciar sesión.
- Ver los platos disponibles.
- Agregar y quitar platos del carrito.
- Indicar modificaciones y la hora de recojo.
- Confirmar el pedido y consultar el estado de sus propios pedidos.

### 👩‍🍳 Cocina

- Recibir los pedidos y ver su detalle.
- Cambiar el estado del pedido.
- Habilitar y deshabilitar platos.
- Abrir y cerrar el local.

### 📊 Finanzas

- Consultar el historial de pedidos del día.
- Consultar la auditoría: cancelaciones, reembolsos y modificaciones, con su
  responsable y motivo.

### 🛠️ Administrador

- Gestionar usuarios y roles: crear, modificar y desactivar.
- Gestionar el menú y el máximo de platos por pedido.
- Cancelar pedidos y registrar reembolsos, indicando el motivo.
- Habilitar y deshabilitar platos, y abrir o cerrar el local.
- Consultar las ganancias, los platos más y menos vendidos y la auditoría.

## 🎯 Alcance

El sistema se centra en **pedidos para recoger**. El envío por Yango es un
servicio aparte, que el cliente paga directamente.

## ⚙️ Tecnologías y método

| Parte | Tecnología |
|---|---|
| Interfaz | React |
| Backend | Django y Flask |
| Base de datos | PostgreSQL |

Los requisitos se obtienen de entrevistas con la dueña y cocinera, la cocinera y
el ayudante del negocio.