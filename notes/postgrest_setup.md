# PostgREST Setup Notes
# dthree_service — roles, configuration, access control

## Overview

PostgREST delegates all access control to PostgreSQL roles. The setup has
three parts:

1. `postgrest/02_roles.sql` — creates roles and grants, applied by postgres
   during container init (after `01_schema.sql`)
2. `postgrest/postgrest.conf` — structural config file mounted into the
   PostgREST container
3. `docker-compose.yaml` changes — mount the conf file, update env vars

---

## File: postgrest/02_roles.sql

```sql
-- PostgREST connects to the database as this role.
-- It has no direct table privileges — it switches to anon or researcher
-- depending on the request's JWT (or lack of one).
CREATE ROLE authenticator WITH LOGIN PASSWORD 'changeme' NOINHERIT;

-- Anonymous (unauthenticated) role.
-- Used for all requests without a valid JWT.
-- Read-only access to the dairy and apps schemas.
CREATE ROLE anon NOLOGIN;
GRANT USAGE ON SCHEMA dairy, apps TO anon;
GRANT SELECT ON ALL TABLES IN SCHEMA dairy TO anon;
GRANT SELECT ON ALL TABLES IN SCHEMA apps TO anon;

-- Authenticated researcher role.
-- Used for requests with a valid JWT containing {"role": "researcher"}.
-- Full read/write access.
CREATE ROLE researcher NOLOGIN;
GRANT USAGE ON SCHEMA dairy, apps TO researcher;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA dairy TO researcher;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA apps TO researcher;

-- PostgREST needs to be able to switch to both roles.
GRANT anon TO authenticator;
GRANT researcher TO authenticator;
```

**Notes:**
- The `authenticator` password should come from an environment variable in
  production. For now a placeholder is fine for local dev.
- `NOINHERIT` on `authenticator` means it doesn't automatically get the
  privileges of `anon` or `researcher` — it switches explicitly, which is
  the correct PostgREST pattern.
- `GRANT SELECT ON ALL TABLES` only covers tables that exist at the time
  the script runs. If new tables are added later, re-run the grants or
  use `ALTER DEFAULT PRIVILEGES`.

---

## File: postgrest/postgrest.conf

```
# Which schemas PostgREST exposes as API endpoints.
# Tables in other schemas (e.g. public) are not accessible via the API.
db-schemas = "dairy, apps"

# Role used for unauthenticated requests.
db-anon-role = "anon"

# Connection pool size.
db-pool = 10

# API server port (inside the container).
server-port = 3000

# Log level: crit, error, warn, info.
log-level = "info"
```

**Not in the conf file** (stays as env vars in compose):
- `PGRST_DB_URI` — contains credentials, varies by environment
- `PGRST_JWT_SECRET` — secret, must come from `.env` / Docker secrets

---

## docker-compose.yaml changes

Replace the existing `postgrest` service with:

```yaml
postgrest:
  image: postgrest/postgrest
  ports:
    - "3000:3000"
  volumes:
    - ./postgrest/postgrest.conf:/etc/postgrest.conf:ro
  command: /etc/postgrest.conf
  environment:
    PGRST_DB_URI: postgres://authenticator:changeme@postgres:5432/${POSTGRES_DB:-appdb}
    PGRST_JWT_SECRET: ${JWT_SECRET}
  depends_on:
    postgres:
      condition: service_healthy
  container_name: server
```

Add to the postgres `volumes` list:
```yaml
- ./postgrest/02_roles.sql:/docker-entrypoint-initdb.d/02_roles.sql:ro
```

Add `JWT_SECRET` to your `.env` file:
```
JWT_SECRET=a-long-random-string-at-least-32-characters
```

---

## Issuing JWTs for researcher access

PostgREST validates JWTs signed with `JWT_SECRET` (HS256). A researcher
token payload looks like:

```json
{
  "role": "researcher",
  "exp": 1800000000
}
```

For local development, generate a token with any JWT tool (jwt.io,
PyJWT, etc.). In Python:

```python
import jwt, time
token = jwt.encode(
    {"role": "researcher", "exp": int(time.time()) + 3600},
    "your-jwt-secret",
    algorithm="HS256"
)
```

Pass it in requests as `Authorization: Bearer <token>`.

---

## After making these changes

Rebuild with a fresh volume (roles only apply on first postgres init):

```bash
docker compose down -v
docker compose up
```

To verify the anon role is working:
```bash
curl http://localhost:3000/buildings   # should return data, no auth needed
```

To verify researcher write access:
```bash
curl -X POST http://localhost:3000/buildings \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"buildingid": "...", ...}'
```
