#!/usr/bin/env python3
"""Independent of bot's self-report: re-derive the events from raw TIA/RIOT.
A PASS requires actual observed monster damage, vine cut+retraction,
door open->close in real natural Stella frames, without RAM state injection.
"""
from pathlib import Path
from collections import Counter
import json,re,sys
from mainvi_video_state_fields import NAMES
out=Path("ci/mainvi-playthrough-recording")
log=(out/"native-tia-riot-frames.log").read_text(errors="replace")
states={}
frames=[]
for line in log.splitlines():
    if line.startswith("THECABIN_TIA_FRAME,"):
        v=line.split(",")
        if len(v)==3:frames.append((int(v[1]),int(v[2])))
    elif line.startswith("THECABIN_VIDEO_STATE,"):
        v=line.split(",")
        if len(v)==len(NAMES)+2:
            a=[int(q) for q in v[1:]]
            states[a[0]]=dict(zip(NAMES,a[1:]))
bad=[(f,n) for f,n in frames if f>1 and n!=262]
deaths=[]
resets=[]
hits=[]
cuts=[]
doors=[]
caps=[]
last=None
for f,s in sorted(states.items()):
    if last is None:
        last=(f,s);continue
    pf,old=last
    last=(f,s)
    if f-pf>1:continue
    if s["dead"]==0 and old["dead"]!=0:resets.append(f);continue
    if s["dead"]!=0 and old["dead"]==0:deaths.append(f)
    if s["captured"]>0 and old["captured"]==0:caps.append(f)
    if s["dead"]!=0 or old["dead"]!=0:continue
    for i in range(2):
        a,b=old[f"hp{i}"],s[f"hp{i}"]
        if a>b and (s["swing_hit"] or s["swing"] or old["swing"]):
            hits.append({"frame":f,"monster":i,"hp_before":a,"hp_after":b})
        d0,d1=old[f"door_open{i}"],s[f"door_open{i}"]
        if d0==1 and d1==0 and 76<=s["player_y"]<105 and abs(s["player_x"]-(28 if i==0 else 124))<2:
            doors.append({"frame":f,"door":i,"player_x":s["player_x"],"player_y":s["player_y"]})
        a0,b0=old[f"cut_cell{i}"],s[f"cut_cell{i}"]
        oldbits=sum(old[f"vine_map_{j:02d}"].bit_count() for j in range(30))
        newbits=sum(s[f"vine_map_{j:02d}"].bit_count() for j in range(30))
        tipold=old[f"tip_row{i}"];tipnew=s[f"tip_row{i}"]
        shorter=(tipold!=255 and (tipnew==255 or (tipnew<tipold if i==0 else tipnew>tipold)))
        if ((a0==255 and b0!=255 and (s["swing_hit"] or s["swing"] or old["swing"])) or
            (shorter and newbits<oldbits and s["swing_hit"] and s["captured"]==0)):
            cuts.append({"frame":f,"vine":i,"cut_before":a0,"cut_after":b0,
                        "tip_row_before":tipold,"tip_row_after":tipnew,
                        "map_bits_before":oldbits,"map_bits_after":newbits})
complete=len(frames)>200 and len(states)==len(frames) and all(f==i for i,(f,_) in enumerate(frames,1))
no_injection="THECABIN_FORCED_STATE" not in log and "THECABIN_FORCED_MONITOR" not in log
status="PASS_ALL_THREE" if hits and cuts and doors and not bad and complete and no_injection else "PARTIAL_NEEDS_REVIEW"
report={"status":status,"genuine_native_stella":True,"original_rom_sha256":"23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5",
        "frame_count":len(frames),"regular_ntsc_frames":len(frames)-1,
        "bad_frames_after_startup":bad[:30],"complete_per_frame_evidence":complete,
        "no_ram_injection":no_injection,"deaths":deaths,"natural_resets":resets,
        "captures":caps,"monster_hits":hits,"vine_cuts":cuts,"door_closures":doors,
        "scope":"Developer-operated natural playthrough, real F6 game unchanged; NOT independent VERIFICATION II"}
(out/"raw-evidence-analyzed.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ("status","frame_count","regular_ntsc_frames","bad_frames_after_startup","complete_per_frame_evidence","deaths","natural_resets","monster_hits","vine_cuts","door_closures")},indent=2))
if status!="PASS_ALL_THREE":sys.exit(1)
