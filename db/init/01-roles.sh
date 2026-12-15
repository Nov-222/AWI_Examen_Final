#!/bin/bash
# Crea los dos usuarios de aplicacion. Se ejecuta solo la primera vez, con el volumen vacio.
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    CREATE ROLE ${DJANGO_DB_USER} LOGIN PASSWORD '${DJANGO_DB_PASSWORD}';
    CREATE ROLE ${FLASK_DB_USER}  LOGIN PASSWORD '${FLASK_DB_PASSWORD}';
EOSQL
