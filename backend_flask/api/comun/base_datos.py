"""Conexion a PostgreSQL con el usuario de solo lectura de Flask. Ademas, cada transaccion se abre en modo lectura:
aunque alguien escribiera un UPDATE por error, la base lo rechazaria."""
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row

from .. import config


@contextmanager
def conexion():
    with psycopg.connect(host=config.DB_HOST, port=config.DB_PORT, dbname=config.DB_NAME, user=config.DB_USER,
                         password=config.DB_PASSWORD, row_factory=dict_row, connect_timeout=5) as con:
        con.read_only = True
        yield con
