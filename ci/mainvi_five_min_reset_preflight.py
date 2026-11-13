#!/usr/bin/env python3
"""Before 5-min recording, prove physical Stella F2 resets the actual ROM."""
import subprocess,sys,time
from pathlib import Path
log=Path(sys.argv[1])
out=Path(sys.argv[2])
def latest():
    if not log.exists():return None
    with log.open("rb") as f:
        f.seek(0,2)
        size=f.tell()
        f.seek(max(0,size-10000))
        for s in reversed(f.read().decode(errors="replace").splitlines()):
            if s.startswith("THECABIN_FRAME_STATE,"):
                try:
                    a=[int(x) for x in s.split(",")[1:]]
                    if len(a)==15:return a
                except ValueError:pass
def key(action):
    subprocess.run(["xdotool",action,"--clearmodifiers","F2"],check=True,timeout=3)
start=time.monotonic()
while time.monotonic()-start<10:
    a=latest()
    if a and a[0]>=100:break
    time.sleep(.1)
else:
    raise SystemExit("FAIL: no genuine Stella frames before RESET preflight")
before=latest()
notes=["frame_before="+str(before[0]),"tick_before="+str(before[2])]
for attempt in range(1,4):
    key("keydown")
    time.sleep(.5*attempt)
    key("keyup")
    time.sleep(.30)
    after=latest()
    notes.extend(["attempt="+str(attempt),"frame_after="+str(after[0]),"tick_after="+str(after[2]),"dead_after="+str(after[1])])
    # 16-bit TIA frame index must continue, while the ROM game Tick returns to
    # near zero, and original player start position is restored.
    expected_tick=(before[2]+after[0]-before[0])%256
    tick_jump=(after[2]-expected_tick)%256
    tick_jump=min(tick_jump,256-tick_jump)
    if after[0]>before[0] and after[2]<72 and tick_jump>30 and after[5]==76 and after[6]==90 and after[1]==0:
        notes.append("PASS: Stella F2 reset confirmed by actual emulated RAM")
        out.write_text("\n".join(notes)+"\n")
        print("\n".join(notes),flush=True)
        break
    time.sleep(.3)
else:
    notes.append("FAIL: F2 did not reset exact game RAM state")
    out.write_text("\n".join(notes)+"\n")
    raise SystemExit("\n".join(notes))
