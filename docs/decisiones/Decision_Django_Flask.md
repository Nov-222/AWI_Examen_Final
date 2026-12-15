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