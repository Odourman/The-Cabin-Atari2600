#!/bin/sh
set -eu
source_dir=$(dirname "$0")
out=${1:?Pass an output directory}
mkdir -p "$out"
for reverse in 0 1; do
    "${DASM:-dasm}" "$source_dir/reverse.asm" -f3 "-DREVERSE=$reverse"         "-o$out/owner-$reverse.bin" "-s$out/owner-$reverse.sym"
done
