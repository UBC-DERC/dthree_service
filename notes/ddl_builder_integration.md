# DDL Builder Integration Notes
# dthree_service — adding the ddl_builder step

These notes document how to wire `ddl_builder` into `dthree_service`, following
the same pattern already established by the `data_model/` Docker step.

---

## Current repo structure (relevant parts)

```
dthree_service/
├── data_model/
│   ├── Dockerfile          ← pattern to follow
│   ├── d3ddlml/            ← YAML source model
│   ├── output.yaml         ← produced by the data_model step
│   └── DESIGN.md
├── data_sources/           ← ingest scripts (later)
├── data/raw/               ← raw CSVs
├── run_ddaml.sh            ← helper to run data_model container
└── (no docker-compose yet — it lives in ddl_builder/)
```

The `data_model/` step takes `d3ddlml/dairymodel.yaml` and produces
`data_model/output.yaml`. The `ddl_builder` step takes that `output.yaml`
and produces `data_model/schema.sql`, which is then applied to PostgreSQL.

---

## Step 1 — Add ddl_builder/Dockerfile

Create `ddl_builder/Dockerfile` in dthree_service, mirroring
`data_model/Dockerfile` exactly in structure. Two build targets: `local`
(for development against a local ddl_builder checkout) and `release`
(installing a pinned version once ddl_builder is on TestPyPi / PyPI).

```dockerfile
# syntax=docker/dockerfile:1
# Generates PostgreSQL DDL SQL from the validated DDAML model (output.yaml).
#
# Building produces schema.sql ready to be applied with psql.
#
# Two build targets:
#
#   release (default): install a pinned ddl_builder version.
#   local:             install from a local ddl_builder checkout.
#                      From the repository root:
#                      docker build --target local \
#                        --build-context ddl_builder_src=../ddl_builder \
#                        -t dthree-ddl-builder ddl_builder
#
# Run from the repository root (see run_ddl_builder.sh):
#   docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" dthree-ddl-builder \
#     data_model/output.yaml --sql data_model/schema.sql

ARG PYTHON_VERSION=3.12
FROM python:${PYTHON_VERSION}-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.11.20 /uv /bin/uv
ENV UV_SYSTEM_PYTHON=1 UV_NO_CACHE=1
WORKDIR /work
ENTRYPOINT ["ddl_builder"]
CMD ["--help"]

# Local build target:
FROM base AS local
COPY --from=ddl_builder_src . /src
RUN uv pip install /src

# Release build target:
FROM base AS release
ARG DDL_BUILDER_SPEC="ddl-builder==2026.12.0b1"
RUN uv pip install "${DDL_BUILDER_SPEC}" \
 --index https://test.pypi.org/simple/ \
 --index-strategy unsafe-best-match
```

**Check before writing this**: confirm the CLI entrypoint name in
`ddl_builder/pyproject.toml` under `[project.scripts]`. The key there
(e.g. `ddl_builder = "ddl_builder.cli:main"`) is what becomes the
command name inside the container. If the key is `ddl-builder`, use that
in ENTRYPOINT instead.

**Also check**: the positional argument name in `cli.py`. The current
code uses `args.yaml` from `parser.add_argument("yaml", ...)`. Confirm
it's positional (no `--`) so the Docker CMD below works correctly.

---

## Step 2 — Add run_ddl_builder.sh

Create `run_ddl_builder.sh` at the dthree_service root, mirroring
`run_ddaml.sh`:

```bash
#!/bin/bash

docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" dthree-ddl-builder \
  data_model/output.yaml --sql data_model/schema.sql
```

Make it executable: `chmod +x run_ddl_builder.sh`

This assumes:
- `data_model/output.yaml` exists (produced by `run_ddaml.sh` first)
- Output goes to `data_model/schema.sql` alongside `output.yaml`

The `schema.sql` location keeps all model artefacts together under
`data_model/`. It can be gitignored (it's generated) or committed
(for reproducibility tracing) — your call.

---

## Step 3 — On database creation

The `ddl_builder` does not need to emit CREATE DATABASE. The PostgreSQL
Docker image (TimescaleDB in this case) already handles database creation
via the `POSTGRES_DB` environment variable on first start. The init
sequence becomes:

1. `run_ddaml.sh` → produces `data_model/output.yaml`
2. `run_ddl_builder.sh` → produces `data_model/schema.sql`
3. `docker compose up` → starts TimescaleDB (creates the DB from `POSTGRES_DB`)
4. Apply schema: `psql -U $POSTGRES_USER -d $POSTGRES_DB -f data_model/schema.sql`

Step 4 can be a small init script in a postgres `docker-entrypoint-initdb.d/`
volume mount, or a one-off `docker compose exec` after the stack is up.
The simplest approach is a separate `run_schema.sh` for now.

---

## Step 4 — Move docker-compose.yaml to dthree_service root

The `docker-compose.yaml` currently lives in `ddl_builder/`. It should move
to the dthree_service root, since that's where the full service stack lives.

Current services in that file (from earlier review):
- TimescaleDB pg17 on port 5435
- PostgREST
- Swagger UI

When moving, update the volume paths in the compose file from relative
paths like `./data` to `../data` or reconfigure relative to the new root.
Also add a brief README note explaining the two-step build (run_ddaml.sh,
then run_ddl_builder.sh) before `docker compose up`.

---

## Step 5 — .gitignore

Add to `dthree_service/.gitignore` (or confirm already present):
```
data_model/output.yaml   # generated — already gitignored?
data_model/schema.sql    # generated
notes/
brainstorming/
```

---

## Recommended build sequence (manual, pre-CI)

```bash
# 1. Build data_model image (local ddlml checkout)
docker build --target local \
  --build-context ddlml_src=../ddlml \
  -t dthree-data-model data_model

# 2. Build ddl_builder image (local checkout)
docker build --target local \
  --build-context ddl_builder_src=../ddl_builder \
  -t dthree-ddl-builder ddl_builder

# 3. Run both steps
./run_ddaml.sh
./run_ddl_builder.sh

# 4. Start the stack
docker compose up -d

# 5. Apply schema
docker compose exec postgres \
  psql -U postgres -d dairy -f /work/data_model/schema.sql
```

Step 5 assumes the postgres container mounts `$PWD:/work`. Adjust if
the compose file uses a different volume name.

---

## Open questions

1. **CLI entrypoint name**: confirm `[project.scripts]` key in ddl_builder
   pyproject.toml — is it `ddl_builder` or `ddl-builder`?

2. **schema.sql location**: should it be `data_model/schema.sql` (alongside
   `output.yaml`) or somewhere else like `data/schema.sql`? The former
   keeps all generated model artefacts together.

3. **schema.sql in git**: commit it (traceability) or gitignore it (generated)?
   Given that `farm.sql` is committed as a golden file in ddl_builder,
   committing `schema.sql` for the dairymodel is consistent.

4. **init script vs manual psql**: for local dev, running psql manually
   is fine. For a CI or reproducible deployment, an `initdb` script that
   auto-applies `schema.sql` on postgres container start is cleaner.
   That's a later step.
