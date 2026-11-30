#!/usr/bin/env python3
"""Natural real-Stella startup arrival proof using read-only TIA/RIOT log.

This is bounded developer verification only; not independent VERIFICATION II.
"""
from pathlib import Path
from collections import Counter
import json,re,sys

root=Path("ci/mainvi-monster-start")
log=(root/"tia-and-monster-states.log").read_text(errors="replace")
frames=[tuple(map(int,v.split(","))) for v in re.findall(r"^THECABIN_TIA_FRAME,([0-9,]+)$",log,re.M)]
cols="dead tick swing previous_fire player_x player_y hp0 hp1 door_timer0 door_timer1 render_phase tip0 tip1 captured".split()
states={}
for raw in re.findall(r"^THECABIN_FRAME_STATE,([0-9,]+)$",log,re.M):
    v=[int(x) for x in raw.split(",")]
    if len(v)==15:states[v[0]]=dict(zip(cols,v[1:]))
first_per_door=[]
for door in range(2):
    seen=[n for n,s in sorted(states.items()) if s[f"hp{door}"]>0]
    first_per_door.append(seen[0] if seen else None)
events=sorted((n,i) for i,n in enumerate(first_per_door) if n is not None)
first=events[0] if len(events)>0 else None
second=events[1] if len(events)>1 else None
boot_short=[(f,n) for f,n in frames[:5] if n!=262]
start_normal=next((i for i,(_,n) in enumerate(frames) if n==262),None)
bad_tia=[(f,n) for f,n in frames[(start_normal or 0):] if n!=262]
sequential=all(i==frame for i,(frame,_) in enumerate(frames,1))
first_window=first is not None and 60<=first[0]<=75
second_window=second is not None and 300<=second[0]<=600
complete_state=len(states)==len(frames)
no_forcing=("THECABIN_FORCED_STATE" not in log) and ("THECABIN_FORCED_MONITOR" not in log)
no_early_death=bool(second) and all(states[n]["dead"]==0 for n in range(1,second[0]+1) if n in states)
pass_all=(len(frames)>=650 and sequential and complete_state and no_forcing and
          start_normal is not None and start_normal<=5 and not bad_tia and
          first_window and second_window and no_early_death)
result={
"status":"PASS" if pass_all else "NEEDS_REVIEW",
"source":"native Stella 6.7.1 TIA/RIOT read-only telemetry; zero RAM injection",
"observed_first_frames_by_door":first_per_door,
"arrival_order":[{"frame":frame,"door":index,"at_ntsc_seconds":round(frame/60,3)}
                 for frame,index in events],
"first_start_around_1s":first_window,
"second_start_between_5_and_10s":second_window,
"player_alive_until_second":no_early_death,
"total_frames":len(frames),
"frame_counts":dict(Counter(n for _,n in frames)),
"first_262_frame_index":start_normal+1 if start_normal is not None else None,
"bad_ntsc_frames_after_initial_startup":bad_tia[:15],
"complete_state":complete_state,"sequential":sequential,"no_forced_state":no_forcing,
"limitations":["single natural startup in Stella, no independent hardware PASS",
"CPU test separately covers 255 seeds * 2 difficulties",
"no new vine geometry integration; game candidate only changes startup scheduling"]
}
(root/"actual_stella_monster_arrival_report.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
if not pass_all:sys.exit(1)
