#!/usr/bin/env bash
# Face Mirror — local only. Uses `claude -p` on your Max plan; no API key.
# MIRROR_MODEL=sonnet ./run.sh   for richer (slower) readings. Default: haiku.
cd "$(dirname "$0")" || exit 1
if [ ! -d .venv ]; then
  python3 -m venv .venv && ./.venv/bin/pip install --quiet flask
fi
exec ./.venv/bin/python server.py
