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