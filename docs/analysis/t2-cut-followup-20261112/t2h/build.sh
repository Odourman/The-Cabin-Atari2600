#!/bin/sh
set -eu
output=${1:?Pass the binary output directory}
mkdir -p "$output"
source_dir=$(dirname "$0")
"${DASM:-dasm}" "$source_dir/cut.asm" -f3 "-o$output/cut-h.bin" "-s$output/cut-h.sym"
