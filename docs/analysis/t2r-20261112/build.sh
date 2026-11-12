#!/bin/sh
set -eu
q=${1:?Pass T2Q directory}
out=${2:?Pass output directory}
mkdir -p "$out"
src=$(dirname "$0")
sed 's/\$8000/\$8500/;s/\$8100/\$8600/g;s/\$8200/\$8700/g' "$q/summary.asm" > "$out/summary-r.asm"
"${DASM:-dasm}" "$out/summary-r.asm" -f3 "-o$out/summary-r.bin" "-s$out/summary-r.sym"
"${DASM:-dasm}" "$src/known.asm" -f3 -DREVERSE=1 "-o$out/known-r.bin" "-s$out/known-r.sym"
