#!/bin/sh
set -eu
out=${1:?Pass output directory}
mkdir -p "$out"
src=$(dirname "$0")
"${DASM:-dasm}" "$src/prefix.asm" -f3 "-o$out/prefix.bin" "-s$out/prefix.sym"
