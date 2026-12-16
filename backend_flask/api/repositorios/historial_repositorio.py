"""Consultas del historial general (HU-13). Solo lectura y sin reglas de negocio.
Todo valor del usuario viaja como parametro; en el SQL solo entran fragmentos fijos de este archivo."""
from ..comun import base_datos

_COLUMNAS = "p.id, p.creado_en, p.estado, u.nombre, u.apellido_paterno, u.apellido_materno"
_TOTAL = "COALESCE(SUM(d.cantidad * d.precio_unitario), 0)"

# Por que columnas se ordena. En la consulta de dentro las columnas llevan p./u.; en la de fuera, pg.
_ORDEN = {
    "creado_en": ["{p}.creado_en"],
    "estado": ["{p}.estado"],
    "cliente": ["{u}.apellido_paterno", "{u}.apellido_materno", "{u}.nombre"],
}


def _orden(campo, descendente, p, u):
    sentido = "DESC" if descendente else "ASC"
    columnas = [c.format(p=p, u=u) for c in _ORDEN[campo]] + [f"{p}.id"]  # el id desempata: la paginacion no se mezcla
    return ", ".join(f"{c} {sentido}" for c in columnas)


def _donde(desde, hasta, estado):
    condiciones, parametros = [], []
    if desde is not None:
        condiciones.append("p.creado_en >= %s")
        parametros.append(desde)
    if hasta is not None:
        condiciones.append("p.creado_en < %s")
        parametros.append(hasta)
    if estado:
        condiciones.append("p.estado = %s")
        parametros.append(estado)
    return ("WHERE " + " AND ".join(condiciones)) if condiciones else "", parametros


def listar_pedidos(desde, hasta, estado, campo, descendente, limite, salto):
    """(filas de la pagina, total que cumple el filtro). `desde` se incluye y `hasta` no."""
    donde, parametros = _donde(desde, hasta, estado)
    if campo == "total":
        # Para ordenar por total hay que sumar las lineas de todos los pedidos filtrados.
        sql = f"""
            SELECT {_COLUMNAS}, {_TOTAL} AS total
            FROM pedido p
            JOIN usuario u ON u.id = p.cliente_id
            LEFT JOIN detalle_pedido d ON d.pedido_id = p.id
            {donde}
            GROUP BY p.id, u.id
            ORDER BY total {"DESC" if descendente else "ASC"}, p.id {"DESC" if descendente else "ASC"}
            LIMIT %s OFFSET %s"""
    else:
        # Primero se elige la pagina y solo despues se suman las lineas de esos pocos pedidos.
        sql = f"""
            SELECT pg.*,
                   (SELECT {_TOTAL} FROM detalle_pedido d WHERE d.pedido_id = pg.id) AS total
            FROM (SELECT {_COLUMNAS}
                  FROM pedido p
                  JOIN usuario u ON u.id = p.cliente_id
                  {donde}
                  ORDER BY {_orden(campo, descendente, "p", "u")}
                  LIMIT %s OFFSET %s) pg
            ORDER BY {_orden(campo, descendente, "pg", "pg")}"""
    with base_datos.conexion() as con:
        filas = con.execute(sql, [*parametros, limite, salto]).fetchall()
        total = con.execute(f"SELECT count(*) AS n FROM pedido p {donde}", parametros).fetchone()["n"]
    return filas, total
