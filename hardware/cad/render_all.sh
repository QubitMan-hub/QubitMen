#!/bin/bash
# Makes the studio pictures in images/ (the booklet pictures come from docs/manual).  Usage: render_all.sh <blender exe> [samples] [scene ...]
cd "$(dirname "$0")/../.."; mkdir -p images; BL="$1"; N="${2:-40}"; shift 2; [ $# = 0 ] && set -- group back fit_test
for s in "$@"; do "$BL" -b --factory-startup -P hardware/cad/render.py -- $s images/$s.png $N 2>&1 | grep -E 'Error|Traceback' ; echo "$s $(date +%H:%M:%S)"; done
