#!/usr/bin/env bash
# Resuelve CONTENT_HOME (la carpeta de marca del proyecto) y ENGINE (este plugin).
ENGINE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONTENT_HOME="${CONTENT_HOME:-$PWD/.content}"
[ -f "$CONTENT_HOME/config.json" ] || { echo "No encuentro $CONTENT_HOME/config.json: corre la skill content-setup o define CONTENT_HOME" >&2; exit 2; }
export ENGINE CONTENT_HOME
