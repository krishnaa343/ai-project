DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = 'nexus_user') THEN
        CREATE ROLE nexus_user WITH LOGIN SUPERUSER PASSWORD 'nexus_password';
    ELSE
        ALTER ROLE nexus_user WITH PASSWORD 'nexus_password';
    END IF;
END
$$;

CREATE DATABASE nexus_db OWNER nexus_user;
GRANT ALL PRIVILEGES ON DATABASE nexus_db TO nexus_user;
