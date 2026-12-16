# syntax=docker/dockerfile:1
# Builds the data loaders for the DThree Database.
#
# This project is used both to support our own research, but also
# as proof of concept for the ddlml specification and ddl_builder.
# But is intended to run directly on the raw data exported from the
# dairy itself, so there is only the one build of the system.
#
# Run from the repository root (see README):
#   docker build -t dthreeloader .
ARG PYTHON_VERSION=3.12
FROM python:${PYTHON_VERSION}-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.20 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_NO_CACHE=1
WORKDIR /app

# Dependencies first: this layer is cached until uv.lock changes
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

# Then the package itself (uv_build needs README.md, since pyproject names it)
COPY README.md ./
COPY src ./src
RUN uv sync --locked --no-dev --no-editable

ENV PATH="/app/.venv/bin:$PATH"
ENTRYPOINT ["dthreeloader"]
CMD ["run", "--all"]