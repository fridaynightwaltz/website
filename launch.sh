#!/bin/bash
set -euo pipefail
site_root=$(cd -- "$(dirname -- "$0")" && pwd -P)
exec python3 "$site_root/scripts/preview.py" "$@"
