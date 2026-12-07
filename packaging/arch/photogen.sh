#!/usr/bin/env bash
# PhotoGen launcher (installed as /usr/bin/photogen).
# Code and web UI live in /usr/lib/photogen; your data (people, specs, outputs, models, settings)
# lives in $PHOTOGEN_ROOT, default ~/.local/share/photogen. Set PHOTOGEN_MODELS to put models on another disk.
LIB=/usr/lib/photogen
export PYTHONPATH="$LIB/src${PYTHONPATH:+:$PYTHONPATH}"
export PHOTOGEN_ROOT="${PHOTOGEN_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/photogen}"
# Models already live on the big drive; override by exporting PHOTOGEN_MODELS yourself.
export PHOTOGEN_MODELS="${PHOTOGEN_MODELS:-/run/media/gee/STUFF/Code/photogen/code/videos/models}"
mkdir -p "$PHOTOGEN_ROOT"
exec python3 -m photogen "$@"
