# syntax=docker/dockerfile:1
# Builds the actual DDL from the exported output.yaml file in
# the data_model/ folder with the ddl-builder script
# at https://github.com/UBC-DERC/ddl-builder.
#
# Building the model validates the ddlml/yaml and writes the
# resolved SQL (output.sql)
#
# This project is used both to support our own research, but also
# as proof of concept for the ddlml specification and ddl construction.
# So the Dockerfile supports two build targets:
#
#   release (default): install a pinned ddl-builder version from TestPyPi.
#   local:             install from a local ddl-builder checkout, to test
#                      unreleased changes. From the repository root:
#                      docker build --target local \
#                        --build-context ddlbuild_src=../ddl_builder \
#                        -t dthree-ddl-builder ddl_builder
#
# Run from the repository root (see README):
#   docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" dthree-ddl-builder \
#     data_model/output.yaml --sql ddl_builder/output.sql

ARG PYTHON_VERSION=3.12
FROM python:${PYTHON_VERSION}-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.11.20 /uv /bin/uv
ENV UV_SYSTEM_PYTHON=1 UV_NO_CACHE=1
WORKDIR /work
ENTRYPOINT ["ddl-builder"]
CMD ["--help"]

# Local build target:
FROM base AS local
COPY --from=ddlbuild_src . /src
RUN uv pip install /src

# Release build target:
FROM base AS release
# Until data-model is on PyPI, install from a git tag. After the beta:
#   --build-arg DATA_MODEL_SPEC="data-model==2026.11.0b1"
ARG DDL_BUILDER_SPEC="ddl-builder==2026.12.0b1.dev4"
RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*
RUN uv pip install "${DDL_BUILDER_SPEC}" \
 --index https://test.pypi.org/simple/ \
 --index-strategy unsafe-best-match
