#!/usr/bin/env bash
# Requires a running PostgreSQL database configured for Open Data Cube.
set -euo pipefail
cd "$(dirname "$0")"

datacube system init
datacube product add s2_product.odc-product.yaml
stac-to-dc \
  --catalog-href=https://earth-search.aws.element84.com/v1/ \
  --collections=sentinel-2-c1-l2a \
  --rename-product=sentinel_2_c1_l2a \
  --bbox=49.72,37.22,49.82,37.29 \
  --datetime=2025-06-01/2025-06-30
