#!/bin/sh
set -eu
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
MANAGED_PYTHON=/Users/liuchenghan/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3

if [ -n "${BLACKBOX_PYTHON:-}" ]; then
  PYTHON_BIN=$BLACKBOX_PYTHON
elif [ -x "$MANAGED_PYTHON" ]; then
  PYTHON_BIN=$MANAGED_PYTHON
else
  PYTHON_BIN=$(command -v python3 || true)
fi

if [ -z "$PYTHON_BIN" ] || [ ! -x "$PYTHON_BIN" ]; then
  echo "Black-Box entry point requires the managed Python runtime (set BLACKBOX_PYTHON to a supported interpreter)." >&2
  exit 2
fi

# run-customer-demo.py performs the version check before importing framework code.
exec "$PYTHON_BIN" "$SCRIPT_DIR/run-customer-demo.py" "$@"
