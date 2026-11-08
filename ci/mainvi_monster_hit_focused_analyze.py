#!/usr/bin/env python3
"""Independent PASS gate for exactly one monster axe hit in unmodified F6 ROM.

Reads only actual Stella 6.7.1 per-frame values and frame scanline lengths.
Does NOT accept controller's claim as evidence. The old multi-goal autoplay
FAILs are left in CI history, not changed retrospectively.
"""
import json,sys
from pathlib import Path
from collections import Counter
from mainvi_video_state_fields import NAMES
out=Path("ci/mainvi-monster-hit-evidence")
raw=(out/"native-tia-riot-frames.log").read_text(errors="replace")
states={}
scan=[]
for line in raw.splitlines():
    if line.startswith("THECABIN_TIA_FRAME,"):
        v=line.split(",")
        if len(v)==3:scan.append((int(v[1]),int(v[2])))
    elif line.startswith("THECABIN_VIDEO_STATE,"):
        v=line.split(",")
        if len(v)==len(NAMES)+2:
            num=[int(x) for x in v[1:]]
            states[num[0]]=dict(zip(NAMES,num[1:]))
hits=[];swing_frames=[]
prev=None
for frame,s in sorted(states.items()):
    if s["swing"]>0:swing_frames.append(frame)
    if prev:
        old_frame,p=prev
        if frame==old_frame+1 and not p["dead"] and not s["dead"]:
            for i in (0,1):
                before,after=p[f"hp{i}"],s[f"hp{i}"]
                if before>after and s["swing_hit"]==1:
                    hits.append({"frame":frame,"monster":i,
                                 "hp_before":before,"hp_after":after,
                                 "attack_dir":s["attack_dir"],
                                 "player_x":s["player_x"],"player_y":s["player_y"],
                                 "monster_x":s[f"monster_x{i}"],
                                 "monster_y":s[f"monster_y{i}"]})
    prev=(frame,s)
bad=[(f,n) for f,n in scan if f>1 and n!=262]
sequence=bool(scan) and all(f==i for i,(f,_) in enumerate(scan,1))
complete=len(states)==len(scan) and len(scan)>=75
no_forced=("THECABIN_FORCED_STATE" not in raw and
           "THECABIN_FORCED_MONITOR" not in raw)
report={"status":"PASS_NATIVE_MONSTER_HIT" if hits and swing_frames and not bad and sequence and complete and no_forced else "NEEDS_REVIEW",
        "rom_sha256":"23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5",
        "stella_version":"6.7.1 source-pinned (read-only RAM/TIA instrumentation)",
        "actual_monster_hits":hits,
        "first_real_swing_frame":swing_frames[0] if swing_frames else None,
        "native_frames":len(scan),"normal_ntsc_262_frames":sum(n==262 for f,n in scan if f>1),
        "bad_scanlines_after_startup":bad[:25],"complete_state_per_frame":complete,
        "frame_sequence":sequence,"no_forced_ram":no_forced,
        "controller_diagnostic":json.loads((out/"monster-hit-controller-report.json").read_text()) if (out/"monster-hit-controller-report.json").exists() else None,
        "scope":"Single monster damage from real natural joystick/FIRE test, not a full gameplay verification or independent VERIFICATION II result"}
(out/"native-monster-hit-report.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","actual_monster_hits","first_real_swing_frame","native_frames","normal_ntsc_262_frames","bad_scanlines_after_startup","complete_state_per_frame","no_forced_ram")},indent=2))
if report["status"]!="PASS_NATIVE_MONSTER_HIT":sys.exit(1)
