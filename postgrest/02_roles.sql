-- PostgREST Connection role:
CREATE ROLE authenticator WITH LOGIN PASSWORD 'your_password' NOINHERIT;

-- Anonymous read-only (most users)
CREATE ROLE anon NOLOGIN;
GRANT USAGE ON SCHEMA dairy, apps TO anon;
GRANT SELECT ON ALL TABLES IN SCHEMA dairy TO anon;
GRANT SELECT ON ALL TABLES IN SCHEMA apps TO anon;

-- Authenticated write access (data ingest and curation)
CREATE ROLE researcher NOLOGIN;
GRANT USAGE ON SCHEMA dairy, apps TO researcher;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA dairy TO researcher;

-- PostgREST switches between these
GRANT anon TO authenticator;
GRANT researcher TO authenticator;
