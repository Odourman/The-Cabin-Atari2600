#!/usr/bin/env bash
# MAIN V: Actual Stella/SDL/Xvfb visual smoke, using unchanged pinned F6 ROM.
set -euo pipefail
ROM="$PWD/experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin"
OUT="$PWD/ci/stella-window-root-timing"
mkdir -p "$OUT"
sha256sum "$ROM" > "$OUT/rom-sha256.txt"
test "$(sha256sum "$ROM" | awk '{print $1}')" = "612a906704776487336aba25d6659449930bd87c431c55ce8971dc5f62bc64ab"
echo "ROM_SHA256=$(cat "$OUT/rom-sha256.txt")"
stella -rominfo "$ROM" > "$OUT/rominfo.log" 2>&1 || true
echo "Stella ROM info:"
head -35 "$OUT/rominfo.log"
export SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy
stella -fullscreen 0 -vsync 0 -video software -autopause 0 -plr.stats 1 -bs F6 -audio.enabled 0 "$ROM" > "$OUT/stella-runtime.log" 2>&1 &
SPID=$!
trap 'kill "$SPID" 2>/dev/null || true; wait "$SPID" 2>/dev/null || true' EXIT
# Xvfb/SDL startup time varies on GitHub runners; poll rather than assuming 3 seconds.
WIN=""
for attempt in $(seq 1 30); do
  if ! kill -0 "$SPID" 2>/dev/null; then
    echo "STELLA_EXITED_EARLY"
    cat "$OUT/stella-runtime.log"
    exit 2
  fi
  WIN="$(xdotool search --onlyvisible --pid "$SPID" 2>/dev/null | tail -1 || true)"
  if [ -z "$WIN" ]; then WIN="$(xdotool search --onlyvisible --name '[Ss]tella' 2>/dev/null | tail -1 || true)"; fi
  if [ -n "$WIN" ]; then break; fi
  sleep 0.5
done
if [ -z "$WIN" ]; then
  echo "STELLA_WINDOW_NOT_FOUND"
  xdotool search --name '.' 2>&1 | head -30 || true
  cat "$OUT/stella-runtime.log"
  exit 3
fi
echo "WINDOW_ID=$WIN WINDOW_NAME=$(xdotool getwindowname "$WIN")"
xdotool getwindowgeometry "$WIN" | tee "$OUT/window-geometry.txt"
# Wait for the first *presented* game frame; a live X window can still be blank at startup.
for n in $(seq 1 12); do
  import -window "$WIN" -silent "$OUT/start.png"
  if python3 - "$OUT/start.png" <<'PY'
from PIL import Image
import sys
im=Image.open(sys.argv[1]).convert("RGB")
colors=im.getcolors(10000)
sys.exit(0 if colors and len(colors)>10 else 1)
PY
  then break; fi
  sleep 0.25
done
xdotool windowactivate --sync "$WIN" >/dev/null 2>&1 || true
xdotool keydown Right
sleep 1
xdotool keyup Right
sleep 1
import -window "$WIN" -silent "$OUT/moved_right.png"
xdotool keydown space
sleep 0.07
import -window "$WIN" -silent "$OUT/fire.png"
sleep 0.3
xdotool keyup space
xdotool keydown F2
sleep 0.3
import -window "$WIN" -silent "$OUT/reset_held.png"
xdotool keyup F2
sleep 0.4
import -window "$WIN" -silent "$OUT/reset.png"
echo "Sampling Stella internal scanline overlay after 15 seconds"
sleep 15
import -window "$WIN" -silent "$OUT/after_15_seconds.png"
sleep 5
import -window "$WIN" -silent "$OUT/after_20_seconds.png"
python3 - <<'PY'
from pathlib import Path
from PIL import Image, ImageChops
import json
folder=Path("ci/stella-window-root-timing")
pics=[]
for name in ("start","moved_right","fire","reset_held","reset","after_15_seconds","after_20_seconds"):
    path=folder/f"{name}.png"
    im=Image.open(path).convert("RGB")
    colors=im.getcolors(maxcolors=1_000_000)
    pics.append({"name":name,"size":list(im.size),"distinct_rgb_colors":len(colors) if colors else "over_1m",
                 "bytes":path.stat().st_size})
out={"stella_window_screenshots":pics,"scope":"actual Stella SDL-X11 window on Xvfb; GUI smoke, not independent visual PASS"}
(folder/"visual-stats.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out,indent=2))
assert all(p["bytes"]>900 for p in pics if p["name"] not in ("reset_held",)), "missing game image from a non-reset screenshot"
PY
echo "STELLA_SCREENSHOTS_CAPTURED=6"
echo 'START_PNG_BASE64_BEGIN'
base64 -w 0 "$OUT/start.png"
echo
echo 'START_PNG_BASE64_END'
