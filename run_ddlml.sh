#!/usr/bin/env bash
# Run the ddlml parser over the DERC data model.
# Builds the dthree-data-model image first if it doesn't exist yet.
#
#   ./run_ddlml.sh             build if needed, then run
#   ./run_ddlml.sh --rebuild   force a rebuild (e.g. after changing ../ddlml)
#
# By default the image installs ddlml from a local checkout at ../ddlml
# (same as docker-compose.yml). Set DDLML_TARGET=release to install the
# pinned version from TestPyPI instead.
# Built with Claude Opus 5.5
#!/bin/bash

set -euo pipefail

IMAGE="dthree-data-model"
TARGET="${DDLML_TARGET:-local}"

# Always work from the repository root, wherever the script is called from.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

rebuild=false
if [[ "${1:-}" == "--rebuild" ]]; then
  rebuild=true
fi

if $rebuild || ! docker image inspect "$IMAGE" >/dev/null 2>&1; then
  echo "Building $IMAGE (target: $TARGET)..."
  build_args=(--target "$TARGET" -t "$IMAGE")
  if [[ "$TARGET" == "local" ]]; then
    if [[ ! -d ../ddlml ]]; then
      echo "error: ../ddlml not found. Clone it next to this repo, or run with DDLML_TARGET=release." >&2
      exit 1
    fi
    build_args+=(--build-context ddlml_src=../ddlml)
  fi
  docker build "${build_args[@]}" data_model
fi

docker run --rm --user "$(id -u):$(id -g)" -v "$ROOT:/work" "$IMAGE" \
  data_model/d3ddlml/dairymodel.yaml --docs docs --output data_model/output.yaml