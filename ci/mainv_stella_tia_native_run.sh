#!/usr/bin/env bash
# Run instrumented official Stella TIA core on unchanged F6 candidate.
# One continuous native scanline count is emitted AFTER every completed TIA frame.
set -euo pipefail
SCENARIO="$1"
EMU="$STELLA_INSTRUMENTED"
ROOT="$GITHUB_WORKSPACE"
ROM="$ROOT/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$ROOT/ci/mainv-tia-native/$SCENARIO"
mkdir -p "$OUT"
test "$(sha256sum "$ROM" | awk '{print $1}')" = "9a6413b401babe3c05f00e4be7782b6ae31b9a9f87aaca3c15f3d3c791c14c71"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
echo "starting $SCENARIO on native Stella frame telemetry with pinned ROM"
THECABIN_TIA_TRACE=1 "$EMU" \
  -fullscreen 0 -vsync 0 -video software -autopause 0 \
  -plr.stats 1 -bs F6 -audio.enabled 0 "$ROM" \
  > "$OUT/stella-stdout.log" 2> "$OUT/tia-frame-log.txt" &
PID=$!
trap 'kill "$PID" 2>/dev/null || true; wait "$PID" 2>/dev/null || true' EXIT
WIN=""
for attempt in $(seq 1 35); do
  if ! kill -0 "$PID" 2>/dev/null; then
    echo "Emulator exited unexpectedly"
    cat "$OUT/tia-frame-log.txt"
    exit 2
  fi
  WIN="$(xdotool search --onlyvisible --pid "$PID" 2>/dev/null | tail -1 || true)"
  if [ -z "$WIN" ]; then
    WIN="$(xdotool search --onlyvisible --name '[Ss]tella' 2>/dev/null | tail -1 || true)"
  fi
  if [ -n "$WIN" ]; then break; fi
  sleep 0.3
done
if [ -z "$WIN" ]; then
  echo "No visible Stella window"
  cat "$OUT/tia-frame-log.txt"
  exit 3
fi
echo "Stella window: $WIN $(xdotool getwindowname "$WIN")"
xdotool windowactivate --sync "$WIN" >/dev/null 2>&1 || true
import -window "$WIN" -silent "$OUT/start.png"
case "$SCENARIO" in
  idle_growth_monsters)
    sleep 30
    ;;
  movement_attack)
    sleep 5
    xdotool keydown Right; sleep 3; xdotool keyup Right
    xdotool keydown Up; sleep 3; xdotool keyup Up
    xdotool keydown Left; sleep 3; xdotool keyup Left
    xdotool keydown Down; sleep 3; xdotool keyup Down
    for n in $(seq 1 14); do
      xdotool keydown space; sleep 0.18; xdotool keyup space; sleep 0.18
    done
    sleep 6
    ;;
  reset)
    sleep 12
    xdotool keydown F2; sleep 0.4; xdotool keyup F2
    sleep 16
    ;;
  *)
    echo "Unknown scenario: $SCENARIO"
    exit 4
    ;;
esac
import -window "$WIN" -silent "$OUT/end.png"
kill "$PID" 2>/dev/null || true
wait "$PID" 2>/dev/null || true
trap - EXIT
echo "recorded $(grep -c '^THECABIN_TIA_FRAME,' "$OUT/tia-frame-log.txt" || true) native frames in $SCENARIO"
