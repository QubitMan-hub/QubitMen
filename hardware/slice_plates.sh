#!/bin/bash
# Test-slices every plate, four at a time.  Usage: slice_plates.sh <PrusaSlicer console exe>
# Prints: plate | plastic | time | exit code | slicer notes
cd "$(dirname "$0")"; PS="$1"; mkdir -p ../build/gcode; export PS
one() { f="$1"; b=$(basename "$f" .3mf); X="--layer-height 0.2"; case "$b" in *SUPPORTS*) X="--support-material --support-material-buildplate-only --layer-height 0.16";; esac
  rm -f "../build/gcode/$b.gcode"; "$PS" --load print_profile.ini $X --brim-width 3 --threads 2 --dont-arrange --export-gcode -o "../build/gcode/$b.gcode" "$f" > "../build/gcode/$b.log" 2>&1; e=$?
  g=$(grep -m1 'filament used \[g\]' "../build/gcode/$b.gcode" | sed 's/.*= //'); t=$(grep -m1 'estimated printing time (normal' "../build/gcode/$b.gcode" | sed 's/.*= //'); w=$(grep -iE 'warn|error|conflict|stab|loose|float|empty|unsupp|bridg|collaps|lost|outside' "../build/gcode/$b.log" | sort -u | head -5 | tr '\n' ' ')
  echo "$b | $g g | $t | exit $e | $w"; }
export -f one
ls plates/*.3mf | xargs -P 4 -I{} bash -c 'one "$1"' _ {}
