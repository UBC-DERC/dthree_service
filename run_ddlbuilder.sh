#!/bin/bash

docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" dthree-ddl-builder \
  data_model/output.yaml --sql data_model/output.sql