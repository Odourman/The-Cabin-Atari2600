#!/usr/bin/env bash
# Run instrumented official Stella TIA core on unchanged F6 candidate.
# One continuous native scanline count is emitted AFTER every completed TIA frame.
set -euo pipefail
SCENARIO="$1"
EMU="$STELLA_INSTRUMENTED"
ROOT="$GITHUB_WORKSPACE"
ROM="$ROOT/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$ROOT/ci/mainv-tia-state/$SCENARIO"
mkdir -p "$OUT"
test "$(sha256sum "$ROM" | awk '{print $1}')" = "81e90ed5f930f98ba34a6e9b2d2e424c23a071e049c9666827fc15b1e9ee4dfa"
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
echo "frame,input_event" > "$OUT/input-events.csv"
mark_input() {
  local f
  f="$(grep '^THECABIN_TIA_FRAME,' "$OUT/tia-frame-log.txt" | tail -1 | cut -d, -f2 || true)"
  printf '%s,%s\n' "$f" "$1" >> "$OUT/input-events.csv"
}
case "$SCENARIO" in
  idle_growth_monsters)
    sleep 30
    ;;
  movement_attack)
    sleep 5
    mark_input "right_start"; xdotool keydown Right; sleep 3; xdotool keyup Right; mark_input "right_end"
    mark_input "up_start"; xdotool keydown Up; sleep 3; xdotool keyup Up; mark_input "up_end"
    mark_input "left_start"; xdotool keydown Left; sleep 3; xdotool keyup Left; mark_input "left_end"
    mark_input "down_start"; xdotool keydown Down; sleep 3; xdotool keyup Down; mark_input "down_end"
    for n in $(seq 1 14); do
      mark_input "attack_${n}_start"; xdotool keydown space; sleep 0.18; xdotool keyup space; mark_input "attack_${n}_end"; sleep 0.18
    done
    sleep 6
    ;;
  movement_only)
    sleep 5
    mark_input "right_start"; xdotool keydown Right; sleep 3; xdotool keyup Right; mark_input "right_end"
    mark_input "up_start"; xdotool keydown Up; sleep 3; xdotool keyup Up; mark_input "up_end"
    mark_input "left_start"; xdotool keydown Left; sleep 3; xdotool keyup Left; mark_input "left_end"
    mark_input "down_start"; xdotool keydown Down; sleep 3; xdotool keyup Down; mark_input "down_end"
    sleep 12
    ;;
  attack_only)
    sleep 10
    for n in $(seq 1 28); do
      mark_input "attack_${n}_start"; xdotool keydown space; sleep 0.18; xdotool keyup space; mark_input "attack_${n}_end"; sleep 0.18
    done
    sleep 10
    ;;
  reset)
    sleep 12
    mark_input "reset_start"; xdotool keydown F2; sleep 0.4; xdotool keyup F2; mark_input "reset_end"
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
