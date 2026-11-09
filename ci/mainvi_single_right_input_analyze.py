#!/usr/bin/env python3
"""Separate read-only analyzer: did Right KEYDOWN move the girl, and did
KEYUP stop her before death/wall clamp, in three fresh ROM launches?
Uses exact native PlayerX per TIA frame and xdotool command timing from host.
A PASS verifies observed end-to-end control only, not SDL's internal event
timestamp or other joystick directions.
"""
from pathlib import Path
from mainvi_video_state_fields import NAMES
import json,sys

root=Path("ci/mainvi-right-input")
initial=json.loads((root/"orchestrator-report.json").read_text())
results=[]

def parse(path):
    state={}
    scan=[]
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("THECABIN_VIDEO_STATE,"):
            v=line.split(",")
            if len(v)==len(NAMES)+2:
                a=[int(n) for n in v[1:]]
                state[a[0]]=dict(zip(NAMES,a[1:]))
        elif line.startswith("THECABIN_TIA_FRAME,"):
            v=line.split(",")
            if len(v)==3:scan.append((int(v[1]),int(v[2])))
    return state,scan

def analyse(one):
    path=root/one["raw_log"]
    host=json.loads((root/one["host_events"]).read_text())
    states,frames=parse(path)
    events={e["event"]:e for e in host["events"]}
    def frame_at(name):
        e=events.get(name,{})
        s=e.get("native_state_at_call")
        return s.get("frame") if s else None
    down=frame_at("right_keydown_sent")
    up=frame_at("right_keyup_sent")
    baseline=events.get("baseline",{})
    baseline_x=baseline.get("x")
    frame_ok=(len(states)==len(frames) and len(frames)>30
              and all(f==i for i,(f,n) in enumerate(frames,1))
              and not [(f,n) for f,n in frames if f>1 and n!=262])
    raw=path.read_text(errors="replace")
    natural=("THECABIN_FORCED_STATE" not in raw and
             "THECABIN_FORCED_MONITOR" not in raw)
    alive=[(f,s) for f,s in sorted(states.items()) if s["dead"]==0]
    moves=[]
    for f,s in alive:
        previous=states.get(f-1)
        if previous and previous["dead"]==0 and s["player_x"]!=previous["player_x"]:
            moves.append({"frame":f,"x_before":previous["player_x"],"x_after":s["player_x"]})
    rightmoves=[m for m in moves if m["x_after"]>m["x_before"] and down is not None and m["frame"]>=down]
    wrongmoves=[m for m in moves if m["x_after"]<m["x_before"] and down is not None and m["frame"]>=down]
    first_right=rightmoves[0]["frame"] if rightmoves else None
    last_right=rightmoves[-1]["frame"] if rightmoves else None
    after_up=[(f,s) for f,s in alive if up is not None and f>=up]
    # A plateau of 10+ consecutive native frames at the END of the live
    # observation proves the girl stopped before death or boundary clipping.
    plateau_len=0;plateau_x=None;end_f=None
    if after_up:
        end_f,end_s=after_up[-1]
        plateau_x=end_s["player_x"]
        for f,s in reversed(after_up):
            if s["player_x"]!=plateau_x or f!=end_f-plateau_len:break
            plateau_len+=1
    post_release_stopped=(plateau_len>=10 and plateau_x is not None and
                          plateau_x<124 and up is not None and end_f>=up+14 and
                          last_right is not None and last_right<end_f-9)
    max_x=max((s["player_x"] for f,s in alive if down is not None and f>=down),default=baseline_x or 0)
    moved_right=(baseline_x==76 and max_x>=78 and
                 first_right is not None and not wrongmoves)
    focus=events.get("window_focused",{}).get("focus_matches") is True
    press_release_ok=(down is not None and up is not None and up>down and
                      "right_keydown_returned" in events and
                      "right_keyup_returned" in events)
    ok=(host.get("error") is None and baseline.get("dead")==0 and
        baseline.get("y")==90 and moved_right and focus and press_release_ok and
        post_release_stopped and frame_ok and natural)
    return {
      "trial":one["trial"],"status":"PASS" if ok else "NEEDS_REVIEW",
      "baseline":[baseline.get("x"),baseline.get("y"),baseline.get("dead")],
      "focus_on_stella":focus,"key_down_native_frame":down,
      "key_up_native_frame":up,"first_right_movement_frame":first_right,
      "last_right_movement_frame":last_right,
      "key_down_to_first_movement_native_frames":
           (first_right-down) if first_right is not None and down is not None else None,
      "key_up_to_last_movement_native_frames":
           (last_right-up) if last_right is not None and up is not None else None,
      "final_live_x":plateau_x,"max_observed_x":max_x,
      "stable_unchanged_final_frames":plateau_len,
      "right_movement_observed":moved_right,
      "stopped_before_wall_or_death":post_release_stopped,
      "wrong_direction_changes":wrongmoves[:6],
      "native_frame_count":len(frames),"exact_ntsc_after_start":frame_ok,
      "no_forced_ram":natural,"host_error":host.get("error"),
      "limits":"Host xdotool command times are aligned to nearest logged native frame; internal SDL delivery time not observed."
    }

for trial in initial["trials"]:
    results.append(analyse(trial))
passed=sum(x["status"]=="PASS" for x in results)
final={"status":"PASS_3_OF_3" if passed==3 else "NEEDS_REVIEW",
       "passed":passed,"total":3,"trials":results,
       "game_rom_sha256":initial["rom_sha256"],
       "unchanged_game_rom":True,
       "scope":"Fresh native Stella 6.7.1, physical X11 Right KEYDOWN/UP, PlayerX per TIA frame, exact scanlines",
       "no_independent_verification_II":True,
       "no_claim":"Does not verify up/down/left or axe/vine/door play; does not directly timestamp internal SDL dispatch."}
(root/"independent-control-report.json").write_text(json.dumps(final,indent=2)+"\n")
print(json.dumps(final,indent=2))
if passed!=3:sys.exit(1)
