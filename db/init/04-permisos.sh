#!/bin/bash
# Django lee y escribe. Flask solo lee. Se ejecuta despues de crear el esquema.
set -e

psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    GRANT CONNECT ON DATABASE ${POSTGRES_DB} TO ${DJANGO_DB_USER}, ${FLASK_DB_USER};
    GRANT USAGE ON SCHEMA public TO ${DJANGO_DB_USER}, ${FLASK_DB_USER};

    GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ${DJANGO_DB_USER};
    GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ${DJANGO_DB_USER};

    GRANT SELECT ON ALL TABLES IN SCHEMA public TO ${FLASK_DB_USER};

    -- Sesiones y codigos de acceso: Flask no necesita verlos.
    REVOKE ALL ON token_refresco, codigo_oauth FROM ${FLASK_DB_USER};
EOSQL
