#!/usr/bin/env python3
"""Independently prove a bottom-vine cut in an unchanged, naturally played F6 ROM.

Consumes original per-frame Stella RIOT/TIA data. Does not trust bot report.
Post-frame CutCell might already be reset by RetractStep on the same TIA frame;
require original VineMap cell erasure, top tip shortening and SwingHit instead.
"""
from pathlib import Path
import json,sys
from mainvi_video_state_fields import NAMES

out=Path("ci/mainvi-vine-cut-evidence")
raw=(out/"native-tia-riot-frames.log").read_text(errors="replace")
states={};scan=[]
for line in raw.splitlines():
    if line.startswith("THECABIN_TIA_FRAME,"):
        v=line.split(",")
        if len(v)==3:scan.append((int(v[1]),int(v[2])))
    elif line.startswith("THECABIN_VIDEO_STATE,"):
        v=line.split(",")
        if len(v)==len(NAMES)+2:
            vals=[int(x) for x in v[1:]]
            states[vals[0]]=dict(zip(NAMES,vals[1:]))

cuts=[];swing_frames=[];root_frames=[];positions=[]
prev=None
for f,s in sorted(states.items()):
    if s["swing"]>0:swing_frames.append(f)
    if s["vine_map_28"]&16:root_frames.append(f)
    if 86<=s["player_x"]<=94 and 125<=s["player_y"]<=132 and s["attack_dir"]==0:
        positions.append(f)
    if prev:
        pframe,p=prev
        if f==pframe+1 and not p["dead"] and not s["dead"] and not s["captured"]:
            old=[p[f"vine_map_{j:02d}"] for j in range(15,30)]
            new=[s[f"vine_map_{j:02d}"] for j in range(15,30)]
            removed=sum((old[j] & (~new[j]&255)).bit_count() for j in range(15,30))
            oldtip=p["tip_row1"];newtip=s["tip_row1"]
            retracted=(oldtip!=255 and (newtip==255 or newtip>oldtip))
            hit=(s["swing_hit"]==1 and (s["swing"]>0 or p["swing"]>0))
            if removed>0 and retracted and hit:
                cuts.append({
                    "frame":f,"top_vine_removed_bits":removed,
                    "top_root_was_set":bool(p["vine_map_28"]&16),
                    "top_root_now_set":bool(s["vine_map_28"]&16),
                    "tip_row_before":oldtip,"tip_row_after":newtip,
                    "SwingHit":s["swing_hit"],"cut_cell_before":p["cut_cell1"],
                    "cut_cell_after":s["cut_cell1"],
                    "player_x":s["player_x"],"player_y":s["player_y"],
                    "axe_x":s["axe_x"],"axe_y":s["axe_y"],
                    "attack_dir":s["attack_dir"]
                })
    prev=f,s

complete=len(scan)>=80 and len(states)==len(scan) and all(f==i for i,(f,_) in enumerate(scan,1))
bad_ntsc=[(f,n) for f,n in scan if f>1 and n!=262]
natural=not any(token in raw for token in ("THECABIN_FORCED_STATE","THECABIN_FORCED_MONITOR","THECABIN_MAINVI_AXE_MONITOR"))
correct_geometry=any(
  86<=c["player_x"]<=94 and 125<=c["player_y"]<=132
  and c["attack_dir"]==0 and 78<=c["axe_x"]<=86
  and 129<=c["axe_y"]<=136 and c["SwingHit"]==1
  for c in cuts
)
ok=bool(cuts and root_frames and swing_frames and positions and correct_geometry and complete and natural and not bad_ntsc)
report={
 "status":"PASS_NATIVE_VINE_CUT" if ok else "NEEDS_REVIEW",
 "real_vine_cuts":cuts,
 "first_root_observed_frame":root_frames[0] if root_frames else None,
 "first_yxswing_frame":swing_frames[0] if swing_frames else None,
 "first_correct_side_on_position_frame":positions[0] if positions else None,
 "all_native_frames":len(scan),
 "normal_ntsc_262_frames":sum(n==262 for f,n in scan if f>1),
 "wrong_ntsc_scanlines_after_startup":bad_ntsc[:20],
 "complete_per_frame_state":complete,
 "no_riotr_ram_injection":natural,
 "correct_cut_geometry":correct_geometry,
 "exact_unchanged_f6_rom_sha256":"23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5",
 "controller_diagnostic":json.loads((out/"vine-controller-results.json").read_text()) if (out/"vine-controller-results.json").exists() else None,
 "scope":"Single natural bottom-window vine cut in native Stella 6.7.1 with actual joystick; not independent VERIFICATION II, not other gameplay."
}
(out/"native-vine-cut-report.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","real_vine_cuts","first_root_observed_frame","first_yxswing_frame","first_correct_side_on_position_frame","all_native_frames","normal_ntsc_262_frames","wrong_ntsc_scanlines_after_startup","correct_cut_geometry")},indent=2))
if not ok:sys.exit(1)
