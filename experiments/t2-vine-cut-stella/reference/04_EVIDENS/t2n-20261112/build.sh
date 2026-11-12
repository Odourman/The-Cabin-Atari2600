#!/bin/sh
set -eu
source_dir=$(dirname "$0")
out=${1:?Pass an output directory}
mkdir -p "$out"
"${DASM:-dasm}" "$source_dir/decode.asm" -f3 "-o$out/decode.bin" "-s$out/decode.sym"
