#!/bin/sh
set -eu
source_dir=$(dirname "$0")
out=${1:?Pass an output directory}
mkdir -p "$out"
"${DASM:-dasm}" "$source_dir/segments.asm" -f3 "-o$out/segments.bin" "-s$out/segments.sym"
