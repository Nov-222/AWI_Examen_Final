# Decisión: generación de datos de volumen

## Problema

El proyecto exige 100 000 registros por tabla del dominio. El restaurante real tiene 8 platos, 4 roles y una sola fila de configuración, así que no todas las tablas pueden ni deben llegar a esa cifra. Se necesitan datos de volumen para comprobar que las listas con paginación, filtros y orden en el servidor, y los índices, responden bien, y que sean coherentes entre sí para que los totales y las métricas den resultados creíbles.

## Decisión

Un script reproducible (`db/seed/seed.py`) que parte de lo que ocurre en el negocio y deriva el resto:

1. Crea los usuarios (3 del personal y 100 000 clientes).
2. Crea los pedidos con sus platos, repartidos en 3 años de operación simulada (del 2023-12-16 al 2026-12-14).
3. Genera la auditoría de cada pedido, siguiendo la máquina de estados.
4. **Deriva** `disponibilidad_diaria` de esos pedidos: `porciones_reservadas` es exactamente la suma de lo pedido ese día.

Al terminar, el script comprueba que las porciones reservadas coinciden con los pedidos y que ningún pedido queda sin detalle. Usa una semilla fija (42) y fechas fijas: con los mismos datos de entrada produce siempre el mismo resultado. Se puede repetir: vacía las tablas de volumen y las vuelve a cargar. Las tablas fijas (`rol`, `plato`, `configuracion`) no se tocan: se cargan al crear la base, también en producción.

## Volumen y justificación por tabla

| Tabla | Filas | Justificación |
|---|---|---|
| `usuario` | 100 003 | Dominio. 3 del personal y 100 000 clientes |
| `usuario_rol` | 100 006 | Dominio. Una fila por rol de cada usuario: crece con `usuario` (el administrador tiene 4) |
| `identidad` | unas 30 000 | Solo los clientes que entran con Google o GitHub (se simula el 30 %). Los demás usan correo y contraseña y no tienen fila. No se infla porque una fila por usuario no sería real |
| `pedido` | 100 000 | Dominio. Es la tabla central: de ella salen las listas, el historial y las métricas |
| `detalle_pedido` | unas 165 000 | Dominio. Cada pedido tiene entre 1 y 3 platos |
| `auditoria` | unas 308 000 | Dominio. Cada pedido deja 3 cambios de estado, más los reembolsos y la apertura y cierre diarios del local |
| `disponibilidad_diaria` | 8 760 | Catálogo calendario. Es una fila por plato y por día: 8 platos × 1 095 días. Llegar a 100 000 exigiría unos 34 años |
| `plato` | 8 | Catálogo. Son los 8 platos del restaurante, con sus precios |
| `rol` | 4 | Catálogo. Los 4 roles del sistema |
| `configuracion` | 1 | Catálogo. Es una sola fila por diseño (`CHECK (id = 1)`) |

## Alternativas descartadas

- **Cargar solo unas pocas filas reales.** No permite comprobar paginación, filtros ni índices con volumen.
- **Inflar todas las tablas hasta 100 000.** Sería repetir 8 platos o 4 roles sin sentido, o inventar 34 años de calendario.
- **Datos aleatorios independientes por tabla.** Los totales, las porciones reservadas y las métricas no coincidirían con los pedidos, y los números de la última jornada serían imposibles de verificar.

## Límites

El volumen es una prueba de rendimiento, no un cálculo de la demanda real: 100 000 pedidos en 3 años son unos 91 por día, más de lo que atiende hoy un restaurante pequeño. Los clientes y sus datos son inventados (correos `@example.com`). Los porcentajes de estado (90 % recogido, 6 % no recogido, 4 % reembolsado) y de modificaciones son supuestos de la simulación.

## Cómo reproducirlo

```
cp .env.example .env              # y cambiar las claves
docker compose up -d db           # crea esquema, catálogo y usuarios (django: lee y escribe; flask: solo lee)
docker compose run --rm seed      # carga el volumen (unos 20 segundos)
```

Para empezar de cero: `docker compose down -v`. Sin `-v` los datos se conservan al reiniciar.
