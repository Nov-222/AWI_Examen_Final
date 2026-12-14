# Máquinas de estados
 
Las entidades con estados son **pedido**, **plato** y **local**. Toda transición que no
figure en las tablas de "Transiciones permitidas" se rechaza.

 ## 1. Pedido
 
```mermaid
stateDiagram-v2
    [*] --> Pendiente
    Pendiente --> En_preparacion: Cocina
    En_preparacion --> Preparado: Cocina
    Preparado --> Recogido: Cocina
    Preparado --> No_recogido: Cocina / cierre
    Preparado --> Reembolsado: Administrador
    Recogido --> Reembolsado: Administrador
    No_recogido --> Reembolsado: Administrador
    Reembolsado --> [*]
```

### Transiciones permitidas
 
| Desde | Hacia | Rol autorizado | Condición |
|---|---|---|---|
| (nuevo) | Pendiente | Cliente | Recojo al menos 30 minutos después (RN-05) |
| Pendiente | En preparación | Cocina | Máximo 6 platos en preparación a la vez (RN-06) |
| En preparación | Preparado | Cocina | Ninguna |
| Preparado | Recogido | Cocina | El cliente recoge el pedido |
| Preparado | No recogido | Cocina o cierre del día | No se recogió hasta la hora de cierre (RN-09) |
| Preparado | Reembolsado | Administrador | Motivo obligatorio |
| Recogido | Reembolsado | Administrador | Motivo obligatorio (RN-11) |
| No recogido | Reembolsado | Administrador | Motivo obligatorio (RN-12) |
 
### Transiciones inválidas
 
| Desde | No puede pasar a | Motivo |
|---|---|---|
| Pendiente | Preparado, Recogido, No recogido | No se puede saltar la preparación |
| Pendiente, En preparación | Reembolsado | Solo se reembolsa desde Preparado, Recogido o No recogido |
| En preparación | Pendiente, Recogido, No recogido | No se retrocede ni se entrega sin estar preparado |
| Preparado | Pendiente, En preparación | No se retrocede |
| Recogido | Cualquiera excepto Reembolsado | El pedido ya se entregó |
| No recogido | Cualquiera excepto Reembolsado | Ya se registró como pérdida |
| Reembolsado | Cualquiera | Estado final |
 
No existe el estado "Cancelado": el negocio prefiere no permitir cancelaciones. Solo se permiten reembolsos y, para solicitarlos, el cliente debe comunicarse directamente con el administrador.

## 2. Plato
 
```mermaid
stateDiagram-v2
    [*] --> Habilitado
    Habilitado --> Deshabilitado: Cocina o Administrador
    Deshabilitado --> Habilitado: Cocina o Administrador
```
 
| Desde | Hacia | Rol autorizado | Condición |
|---|---|---|---|
| Habilitado | Deshabilitado | Cocina o Administrador | Los pedidos ya confirmados continúan (RN-04) |
| Deshabilitado | Habilitado | Cocina o Administrador | Confirmación manual, nunca automática (RN-10) |
 
**Inválido:** pedir un plato deshabilitado, o que un cliente o Finanzas cambie su estado.

## 3. Local
 
```mermaid
stateDiagram-v2
    [*] --> Cerrado
    Cerrado --> Abierto: Cocina o Administrador
    Abierto --> Cerrado: Cocina o Administrador
```
 
| Desde | Hacia | Rol autorizado | Condición |
|---|---|---|---|
| Cerrado | Abierto | Cocina o Administrador | Se pregunta qué platos deshabilitados se habilitan (RN-10) |
| Abierto | Cerrado | Cocina o Administrador | Sin pedidos en Pendiente ni En preparación (RN-08) |
 
Al cerrar, los pedidos que sigan en Preparado pasan a No recogido (RN-09).
 
**Inválido:** cerrar con pedidos pendientes, o que un cliente o Finanzas abra o cierre el local.