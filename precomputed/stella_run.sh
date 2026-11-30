#!/usr/bin/env bash
set -euo pipefail
O="$PWD/stella-evidence"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy THECABIN_TIA_TRACE=1 THECABIN_REALTIME=1 CABIN_SECONDS=30
"$STELLA" -fullscreen 0 -vsync 0 -speed 100 -turbo 0 -video software -autopause 0 -plr.stats 0 -bs F6 -audio.enabled 0 "$PWD/precomputed/build/TheCabin_Precomputed_NTSC_F6.bin" > "$O/stella.stdout" 2> "$O/tia.log" &
SPID=$!
trap 'kill "$SPID" 2>/dev/null || true' EXIT
WIN=""
for i in $(seq 1 100); do
  kill -0 "$SPID" || { tail -30 "$O/tia.log"; exit 2; }
  WIN=$(xdotool search --onlyvisible --pid "$SPID" 2>/dev/null | tail -1 || true)
  test -z "$WIN" || break
  sleep .15
done
test -n "$WIN"
xdotool windowfocus "$WIN" || true
ffmpeg -nostdin -hide_banner -loglevel warning -y -f x11grab -draw_mouse 0 -framerate 60 -video_size 960x720 -i "$DISPLAY+0,0" -t "$CABIN_SECONDS" -an -c:v libx264 -preset veryfast -crf 23 -pix_fmt yuv420p "$O/gameplay.mp4" > "$O/ffmpeg.log" 2>&1 &
VPID=$!
python3 precomputed/stella_agent.py "$O/tia.log" precomputed/build/bank1.sym "$WIN" precomputed/catalog.json "$O/input.csv"
wait "$VPID"
import -window "$WIN" "$O/end.png"
kill "$SPID" || true
wait "$SPID" || true
python3 precomputed/stella_summary.py "$O/tia.log" precomputed/build/bank1.sym "$O/summary.json"
ffprobe -v error -show_entries format=duration,size -of json "$O/gameplay.mp4" > "$O/video-info.json"
