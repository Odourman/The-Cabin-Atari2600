#!/usr/bin/env bash
# MAIN VI corrected free-axe test (with two unchanged capture controls). ROM exact; four RIOT injections.
# This is NOT a natural playthrough or independent verification.
set -euo pipefail
ROOT="$GITHUB_WORKSPACE"
ROM="$ROOT/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$ROOT/ci/forced-stella"
mkdir -p "$OUT"
test "$(sha256sum "$ROM" | cut -d' ' -f1)" = "cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
THECABIN_TIA_TRACE=1 THECABIN_FORCE_TEST=1 "$STELLA_INSTRUMENTED" \
  -fullscreen 0 -vsync 0 -video software -autopause 0 \
  -plr.stats 1 -bs F6 -audio.enabled 0 "$ROM" \
  > "$OUT/stella.stdout" 2> "$OUT/tia-and-forced-states.log" &
PID=$!
trap 'kill "$PID" 2>/dev/null || true; wait "$PID" 2>/dev/null || true' EXIT
WIN=""
for n in $(seq 1 50); do
  if ! kill -0 "$PID" 2>/dev/null; then echo "Stella exited early"; cat "$OUT/tia-and-forced-states.log"; exit 2; fi
  WIN="$(xdotool search --onlyvisible --pid "$PID" 2>/dev/null | tail -1 || true)"
  if [ -n "$WIN" ]; then break; fi
  sleep 0.2
done
test -n "$WIN" || { echo "Stella window missing"; exit 3; }
xdotool windowactivate --sync "$WIN" >/dev/null 2>&1 || true
echo "frame_marker,input_event" > "$OUT/input-events.csv"
last_frame() { grep '^THECABIN_TIA_FRAME,' "$OUT/tia-and-forced-states.log" | tail -1 | cut -d, -f2 || true; }
event() { echo "$(last_frame),$1" >> "$OUT/input-events.csv"; }
wait_marker() {
  local mark="$1" found=0
  for n in $(seq 1 350); do
    if grep -q "^THECABIN_FORCED_STATE,$mark," "$OUT/tia-and-forced-states.log"; then found=1;break;fi
    if ! kill -0 "$PID" 2>/dev/null; then echo "Stella exited waiting for $mark";exit 4;fi
    sleep 0.1
  done
  test "$found" -eq 1 || { echo "Timed out waiting for forced marker $mark"; exit 5; }
  event "forced_marker_$mark"
}
capture_inputs() {
  local label="$1"
  xdotool keydown Right
  event "right_hold_start"
  sleep 0.65
  for i in 1 2 3; do
    event "escape_down"
    xdotool keydown space
    sleep 0.12
    xdotool keyup space
    event "escape_up"
    sleep 0.22
  done
  xdotool keyup Right
  event "right_hold_end"
}
axe_inputs() {
  local label="$1"
  # MAIN VI: stationary UP-facing attack. Do NOT move the player into capture.
  # RIOT state sets AttackDir=2 (UP), Direction=15 (neutral), Player=(76,90).
  event "axe_neutral_no_movement"
  sleep 0.06
  event "axe_down"
  xdotool keydown space
  sleep 0.16
  xdotool keyup space
  event "axe_up"
  sleep 0.08
}
wait_marker 200
import -window "$WIN" -silent "$OUT/top_capture_1.png"
capture_inputs first
wait_marker 700
import -window "$WIN" -silent "$OUT/top_capture_2.png"
capture_inputs second
wait_marker 1100
import -window "$WIN" -silent "$OUT/axe_cut_1.png"
axe_inputs first
wait_marker 1500
import -window "$WIN" -silent "$OUT/axe_cut_2.png"
axe_inputs second
sleep 4
import -window "$WIN" -silent "$OUT/final.png"
kill "$PID" 2>/dev/null || true
wait "$PID" 2>/dev/null || true
trap - EXIT
echo "NATIVE_TIA_FRAMES=$(grep -c '^THECABIN_TIA_FRAME,' "$OUT/tia-and-forced-states.log" || true)"
echo "FORCED_CAPTURE_CUT_EVENTS=$(grep -c '^THECABIN_FORCED_STATE,' "$OUT/tia-and-forced-states.log" || true)"
