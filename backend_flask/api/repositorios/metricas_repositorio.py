"""Consultas de las metricas (HU-18). Solo lectura y sin reglas de negocio.
Todo valor del usuario viaja como parametro; en el SQL solo entran fragmentos fijos de este archivo."""
from ..comun import base_datos


def _donde(desde, hasta):
    """Pedidos que cuentan como venta: todos menos los `reembolsado` (ARTEFACTO.md, seccion 9).
    Un `no_recogido` si cuenta. `desde` se incluye y `hasta` no."""
    condiciones, parametros = ["p.estado <> 'reembolsado'"], []
    if desde is not None:
        condiciones.append("p.creado_en >= %s")
        parametros.append(desde)
    if hasta is not None:
        condiciones.append("p.creado_en < %s")
        parametros.append(hasta)
    return "WHERE " + " AND ".join(condiciones), parametros


def leer_metricas(desde, hasta):
    """(suma de lineas, suma de reembolsos parciales, ventas por plato) del periodo.
    Los reembolsos parciales se asignan al periodo por la fecha del pedido, y solo cuentan los de pedidos
    que siguen contando como venta (si el pedido se reembolso del todo, su total ya no se suma)."""
    donde, parametros = _donde(desde, hasta)
    with base_datos.conexion() as con:
        ventas = con.execute(f"""
            SELECT COALESCE(SUM(d.cantidad * d.precio_unitario), 0) AS ventas
            FROM detalle_pedido d
            JOIN pedido p ON p.id = d.pedido_id
            {donde}""", parametros).fetchone()["ventas"]
        reembolsos = con.execute(f"""
            SELECT COALESCE(SUM(a.monto), 0) AS reembolsos
            FROM auditoria a
            JOIN pedido p ON p.id = a.pedido_id
            {donde} AND a.accion = 'reembolso_parcial'""", parametros).fetchone()["reembolsos"]
        # Todos los platos del catalogo, tambien los que no vendieron nada (cantidad 0).
        platos = con.execute(f"""
            WITH vendido AS (
                SELECT d.plato_id, SUM(d.cantidad) AS cantidad
                FROM detalle_pedido d
                JOIN pedido p ON p.id = d.pedido_id
                {donde}
                GROUP BY d.plato_id)
            SELECT pl.id, pl.nombre, COALESCE(v.cantidad, 0) AS cantidad
            FROM plato pl
            LEFT JOIN vendido v ON v.plato_id = pl.id
            ORDER BY cantidad DESC, pl.nombre ASC""", parametros).fetchall()
    return ventas, reembolsos, platos
