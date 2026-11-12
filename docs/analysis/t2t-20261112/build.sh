#!/bin/sh
set -eu
out=${1:?Pass output directory}
mkdir -p "$out"
src=$(dirname "$0")
"${DASM:-dasm}" "$src/sector.asm" -f3 "-o$out/sector.bin" "-s$out/sector.sym"
