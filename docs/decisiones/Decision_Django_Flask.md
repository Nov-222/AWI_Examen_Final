# Decisión: reparto entre Django y Flask

## Contexto

El enunciado exige dos servidores con responsabilidades distintas y una sola base de datos.
Además, cada regla de negocio debe poder cambiarse en un solo lugar del servidor.

El sistema tiene dos tipos de trabajo: operar el negocio (pedidos, menú, local, usuarios y
reembolsos), que modifica datos y aplica la mayoría de las reglas, y analizarlo (historial,
ganancias, platos más vendidos y auditoría), que solo consulta. La administradora pidió
revisar ingresos, platos vendidos y el más y el menos vendido (Entrevista 1: P13).

## Decisión

Django ejecuta el negocio y Flask lo analiza.

| Vista o función | Servidor |
|---|---|
| Inicio de sesión, registro y emisión del token | Django |
| Cliente: menú, carrito, historial de compras y cuenta | Django |
| Cocina: pedidos, local, platos y disponibilidad | Django |
| Administrador: usuarios, menú, configuración y registro de reembolsos | Django |
| Finanzas: historial general y última jornada | Flask |
| Administrador: métricas y consulta de auditoría | Flask |

- Django lee y escribe en PostgreSQL.
- Flask usa un usuario de la base de datos con permiso de solo lectura.
- Django escribe la auditoría; Flask solo la consulta.

## Alternativas descartadas

| Alternativa | Motivo del descarte |
|---|---|
| Django para cocina y administración; Flask para clientes y finanzas (por rol) | Crear un pedido aplica varias reglas (RN-04, RN-05, RN-13 y RN-14). Con Flask creando pedidos y Django cambiando sus estados, las reglas quedarían repartidas en dos servidores y habría que mantener el mismo modelo en ambos |
| Todo en Django y Flask casi vacío | No cumple que cada servidor tenga una responsabilidad propia |
| Flask para autenticación y notificaciones | Django ya trae usuarios y manejo seguro de contraseñas. Las notificaciones no salen de ninguna entrevista |
| Dos bases de datos, una por servidor | Obliga a sincronizar datos y duplicar información. El enunciado habla de una sola base |

## Consecuencias

- Cada regla vive en un solo lugar, en Django, con sus pruebas automáticas.
- Flask no puede modificar datos aunque tenga un error, porque la base de datos se lo impide.
- Django concentra más trabajo que Flask.
- Los cambios en las tablas deben coordinarse, porque ambos servidores las leen.