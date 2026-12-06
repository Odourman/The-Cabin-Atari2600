#!/usr/bin/env bash
# Host-only compatibility launcher for the unmodified official Atari 2600 kit.
# Usage: bash atari2600-x11-bootstrap.sh /path/to/kit /path/to/new-smoke-results
set -euo pipefail
if [[ $# != 2 ]]; then
  echo "Usage: $0 KIT_DIRECTORY NEW_SMOKE_OUTPUT" >&2; exit 2
fi
kit=$(realpath "$1")
out=$(realpath -m "$2")
[[ -f "$kit/bootstrap.sh" && -f "$kit/SHA256SUMS.txt" ]] || { echo 'Missing official kit files' >&2; exit 2; }
[[ ! -e "$out" && ! -L "$out" ]] || { echo 'Use a fresh smoke output path' >&2; exit 2; }
command -v xvfb-run >/dev/null
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
chosen=''
# Do not rely on broken Debian alternatives or on the first binary in PATH.
for candidate in /usr/bin/magick-im7.q16 /usr/bin/magick-im7.q16hdri /usr/bin/magick "$(command -v magick || true)"; do
  [[ -n "$candidate" && -x "$candidate" ]] || continue
  candidate=$(realpath "$candidate")
  rm -f "$scratch/probe.ppm"
  if xvfb-run -a -s '-screen 0 640x480x24' "$candidate" import -window root "$scratch/probe.ppm" >"$scratch/probe.log" 2>&1 &&
     [[ -s "$scratch/probe.ppm" ]] &&
     [[ $("$candidate" "$scratch/probe.ppm" -depth 8 rgb:- | wc -c) -eq 921600 ]]; then
    chosen=$candidate; break
  fi
  echo "Rejected capture backend: $candidate" >&2
 done
[[ -n "$chosen" ]] || { echo 'No working X11 ImageMagick backend; install a distro build with X11 support or use a separately qualified screenshot backend.' >&2; exit 1; }
export ATARI_X11_MAGICK="$chosen"
printf 'Qualified X11 backend: %s\n' "$ATARI_X11_MAGICK"
"$ATARI_X11_MAGICK" -version
mkdir "$scratch/compat"
cat > "$scratch/compat/import" <<'WRAPPER'
#!/bin/sh
exec "$ATARI_X11_MAGICK" import "$@"
WRAPPER
cat > "$scratch/compat/convert" <<'WRAPPER'
#!/bin/sh
exec "$ATARI_X11_MAGICK" "$@"
WRAPPER
chmod 700 "$scratch/compat/import" "$scratch/compat/convert"
# Changes are scoped to this process tree; never rewrite system links or kit files.
PATH="$scratch/compat:$PATH" bash "$kit/bootstrap.sh" "$out"
