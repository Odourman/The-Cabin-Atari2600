#!/usr/bin/env bash
# Five uninterrupted real Stella minutes, including death resets. No cut/edit.
set -euo pipefail
ROOT="$GITHUB_WORKSPACE"
ROM="$ROOT/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$ROOT/ci/mainvi-five-min"
mkdir -p "$OUT"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
sha256sum "$ROM" | tee "$OUT/ROM_SHA256.txt"
echo "Emulator: $STELLA_INSTRUMENTED" | tee "$OUT/README.txt"
echo "300 seconds of uncut 960x720 60fps X11 screen capture from REAL Stella and REAL F6 ROM." >> "$OUT/README.txt"
echo "Only input is hardware-equivalent joystick/FIRE/F2 RESET. No emulated RAM writes." >> "$OUT/README.txt"
THECABIN_PACE_MONSTER_TEST=1 THECABIN_TIA_TRACE=1 "$STELLA_INSTRUMENTED" \
  -fullscreen 1 -vsync 0 -speed 100 -turbo 0 -video software -autopause 0 \
  -plr.stats 0 -bs F6 -audio.enabled 0 "$ROM" \
  > "$OUT/stella.stdout" 2> "$OUT/tia-state.log" &
STELLA_PID=$!
PLAYER_PID=""
cleanup() {
 test -z "$PLAYER_PID" || kill -TERM "$PLAYER_PID" 2>/dev/null || true
 kill -TERM "$STELLA_PID" 2>/dev/null || true
}
trap cleanup EXIT
WIN=""
for i in $(seq 1 100); do
 if ! kill -0 "$STELLA_PID" 2>/dev/null; then echo "Stella terminated"; exit 3; fi
 WIN="$(xdotool search --onlyvisible --pid "$STELLA_PID" 2>/dev/null | tail -1 || true)"
 test -z "$WIN" || break
 sleep .15
done
test -n "$WIN" || { echo "Stella window missing"; exit 4; }
xdotool windowactivate "$WIN" >/dev/null 2>&1 || true
# Verify RESET really works before starting an uncut 300s screen recording.
python3 "$ROOT/ci/mainvi_five_min_reset_preflight.py" "$OUT/tia-state.log" "$OUT/reset-preflight.txt"
# Leave FFmpeg running even if the player dies or the controller has to reset.
python3 "$ROOT/ci/mainvi_five_min_player.py" "$OUT/tia-state.log" "$WIN" "$OUT/actual-input-events.csv" \
 > "$OUT/autoplayer.log" 2>&1 &
PLAYER_PID=$!
# Record the actual emulator display, at 60 frames/s for 300 wall-clock seconds.
# Never splice or repeat prior recordings.
ffmpeg -hide_banner -loglevel warning -stats -y -f x11grab -draw_mouse 0 \
 -framerate 60 -video_size 960x720 -i "$DISPLAY+0,0" \
 -t 300 -an -c:v libx264 -preset veryfast -crf 22 \
 -pix_fmt yuv420p -movflags +faststart \
 "$OUT/TheCabin_5min_AKTA_Stella_spelning_60fps.mp4" \
 > "$OUT/ffmpeg.stdout" 2> "$OUT/ffmpeg.stderr"
test -s "$OUT/TheCabin_5min_AKTA_Stella_spelning_60fps.mp4"
kill -TERM "$PLAYER_PID" 2>/dev/null || true
wait "$PLAYER_PID" 2>/dev/null || true
PLAYER_PID=""
ffprobe -v error -show_entries format=duration,size:stream=width,height,avg_frame_rate,nb_frames \
 -of default=noprint_wrappers=1 "$OUT/TheCabin_5min_AKTA_Stella_spelning_60fps.mp4" \
 | tee "$OUT/video-metadata.txt"
sha256sum "$OUT/TheCabin_5min_AKTA_Stella_spelning_60fps.mp4" | tee "$OUT/video-sha256.txt"
python3 "$ROOT/ci/mainvi_five_min_analysis.py" "$OUT"
# keep the raw trace as independent proof of actual 6502/TIA frames
