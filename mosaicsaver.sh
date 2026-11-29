#!/bin/sh
# Lanceur : ./mosaicsaver.sh [index|preview|run|daemon|config]
# Mosaic Saver — Copyright (c) 2026 Denis Grenier & Claude AI (Anthropic) — licence PolyForm Noncommercial 1.0.0
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR" && exec "$DIR/.venv/bin/python" -m mosaicsaver "$@"
