# Decisión: reparto entre Django y Flask

## Contexto

El enunciado exige dos servidores con responsabilidades distintas y una sola base de datos.
Además, cada regla de negocio debe poder cambiarse en un solo lugar del servidor.

El sistema tiene dos tipos de trabajo: operar el negocio (pedidos, menú, local, usuarios y
reembolsos), que modifica datos y aplica la mayoría de las reglas, y analizarlo (historial,
ganancias, platos más vendidos y auditoría), que solo consulta. La administradora pidió
revisar ingresos, platos vendidos y el más y el menos vendido (Entrevista 1: P13).