# Diagrama de componentes

![Diagrama de componentes](Diagrama_De_Componentes.png)

El código del diagrama está en [Diagrama_de_Componentes.puml](Diagrama_de_Componentes.puml).

## Partes del sistema

| Parte | Responsabilidad | Componentes |
|---|---|---|
| React | Interfaz para todos los roles | Autenticación, Cliente, Cocina, Finanzas, Administrador y Cliente de la API |
| Django | Operación del negocio | Autenticación y token, Usuarios y roles, Menú y disponibilidad, Pedidos y reembolsos, Local y configuración, Reglas de negocio |
| Flask | Análisis de la información | Historial y jornada, Métricas y Auditoría |
| PostgreSQL | Almacenamiento | Una sola base de datos para ambos servidores |
| Google y GitHub | Servicios externos | Inicio de sesión mediante OAuth |

## Capas de Django y Flask

| Capa | Responsabilidad |
|---|---|
| Rutas | Reciben la petición, verifican token y rol, validan el formato y responden |
| Servicios | Aplican las reglas, comprueban a quién pertenece cada recurso y manejan las transacciones |
| Repositorios | Consultan y guardan los datos, con paginación, filtros y orden |

En Django, la capa de rutas incluye `urls`, `views` y `serializers`.

## Comunicación

| Desde | Hacia | Forma |
|---|---|---|
| Vistas de React | Cliente de la API | Interna |
| Cliente de la API | Django y Flask | HTTPS, JSON y token |
| Django | Google y GitHub | OAuth |
| Django | PostgreSQL | Lectura y escritura |
| Flask | PostgreSQL | Solo lectura |

## Decisiones

- **Django ejecuta el negocio y Flask lo analiza.** Así cada regla vive en un solo lugar.
- **Un solo token.** Django lo emite; ambos servidores verifican el token y el rol.
- **Flask con un usuario de solo lectura** en la base de datos, para que no pueda modificar
  información.
- **Reglas en un módulo de Django.** Valores como los 30 minutos de anticipación o el máximo
  de platos por pedido se cambian en un solo lugar y se comprueban con pruebas automáticas.
  React no los copia; los pide a la API.