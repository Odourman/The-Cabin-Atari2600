#!/bin/sh
set -eu
out=${1:?Pass output directory}
mkdir -p "$out"
src=$(dirname "$0")
"${DASM:-dasm}" "$src/stream.asm" -f3 "-o$out/stream.bin" "-s$out/stream.sym"
