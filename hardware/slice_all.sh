#!/bin/bash
# Test-slices every part, prints time, plastic and any slicer warning.  Usage: slice_all.sh <PrusaSlicer console exe> <bot|common>
cd "$(dirname "$0")"; PS="$1"; N="$2"; mkdir -p ../build/gcode
for f in stl/$N/*.stl; do b=$(basename "$f" .stl); X="--layer-height 0.2"; case "$b" in *_shell) X="--support-material --support-material-buildplate-only --layer-height 0.16";; esac
  "$PS" --load print_profile.ini $X --export-gcode -o "../build/gcode/$b.gcode" "$f" > "../build/gcode/$b.log" 2>&1
  g=$(grep -m1 'filament used \[g\]' "../build/gcode/$b.gcode" | sed 's/.*= //'); t=$(grep -m1 'estimated printing time (normal' "../build/gcode/$b.gcode" | sed 's/.*= //'); w=$(grep -iE 'warn|error|stab|loose|float|empty|unsupp|bridg|collaps' "../build/gcode/$b.log" | head -4 | tr '\n' ' ')
  echo "$b | $g g | $t | $w"; done
