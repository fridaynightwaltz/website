#!/bin/bash
# Upload only files reachable from index.shtml, plus required Apache configuration.
set -euo pipefail
site_root=$(cd -- "$(dirname -- "$0")" && pwd -P)
case "${1:-}" in
    '') options=(-av) ;;
    --dry-run) options=(-av --dry-run --checksum --itemize-changes) ;;
    *) echo "Usage: $0 [--dry-run]" >&2; exit 2 ;;
esac
if (( $# > 1 )); then
    echo "Usage: $0 [--dry-run]" >&2
    exit 2
fi
manifest=$(mktemp)
trap 'rm -f "$manifest"' EXIT
python3 "$site_root/scripts/site_files.py" --null > "$manifest"
rsync "${options[@]}" --from0 --files-from="$manifest" "$site_root/" fnw@victor.he.net:public_html/
