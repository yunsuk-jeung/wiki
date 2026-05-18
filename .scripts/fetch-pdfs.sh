#!/usr/bin/env bash
# Wrapper around fetch-pdfs.py — see that file for full docs.
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/fetch-pdfs.py" "$@"
