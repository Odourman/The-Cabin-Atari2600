#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
evidence="$root/04_EVIDENS"
inputs="$root/06_TESTDATA/t2e-input"
t2f="$evidence/t2f-20261111"
t2g="$evidence/t2g-20261112"
follow="$evidence/t2-cut-followup-20261112"
t2v="$evidence/t2v-20261112"
output=$(mktemp -d)
trap 'rm -rf "$output"' EXIT
export PYTHONDONTWRITEBYTECODE=1

sh "$t2g/build.sh" "$t2f" "$output"
sh "$follow/t2h/build.sh" "$output"
sh "$follow/t2i/build.sh" "$output"
sh "$follow/t2k/build.sh" "$output"
sh "$t2v/build.sh" "$output"
python3 "$t2v/bench.py" "$inputs" "$t2f" "$t2g" "$follow/t2h" "$follow/t2i" "$output" > "$output/dual.json"
python3 "$t2v/bench.py" "$inputs" "$t2f" "$t2g" "$follow/t2h" "$follow/t2i" "$output" union > "$output/union.json"
cmp "$t2v/results.json" "$output/dual.json"
cmp "$t2v/union-results.json" "$output/union.json"
printf '%s\n' 'T2V: båda py65-resultaten matchar evidensen byte för byte.'
