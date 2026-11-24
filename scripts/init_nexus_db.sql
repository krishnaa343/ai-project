-- Template initialization script for nexus_db.
-- Usage with psql: psql -v db_password="<strong_password>" -f init_nexus_db.sql
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'nexus_user') THEN
        CREATE ROLE nexus_user WITH LOGIN SUPERUSER;
    END IF;
END
$$;

ALTER ROLE nexus_user WITH PASSWORD :'db_password';
SELECT '1' FROM pg_database WHERE datname = 'nexus_db' \gexec
CREATE DATABASE nexus_db OWNER nexus_user;
GRANT ALL PRIVILEGES ON DATABASE nexus_db TO nexus_user;
