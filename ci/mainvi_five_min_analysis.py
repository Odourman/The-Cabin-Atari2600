#!/usr/bin/env python3
"""Audit genuine emulator video; never count a RESET as a monster kill or door closure."""
import csv,json,subprocess,sys
from collections import Counter
from pathlib import Path
out=Path(sys.argv[1])
events=list(csv.DictReader((out/"actual-input-events.csv").open()))
actions=Counter(e["action"] for e in events)
attempts=Counter(e["comment"] for e in events if e["action"].startswith("direction:"))
scans=Counter()
frames=0; dead_frames=0; deaths=0; confirmed_resets=0
hits=0; kills=0; door_closes=0; cuts=0
first_death_frame=None
dead_spans=[]
current_dead=0
current_reset=False
prev_dead=None; prev_hp=None; prev_player=None
prev_door=None;prev_cut=None
movement_frames=0
seen_player_positions=set()
with (out/"tia-state.log").open(errors="replace") as log:
 for line in log:
  if line.startswith("THECABIN_TIA_FRAME,"):
   try:
    a=line.strip().split(",")
    frames+=1;scans[int(a[2])]+=1
   except (ValueError,IndexError):pass
  elif line.startswith("THECABIN_FRAME_STATE,"):
   try:
    a=[int(v) for v in line.strip().split(",")[1:]]
    if len(a)!=15:continue
    fnum=a[0];dead=a[1];pos=(a[5],a[6]);hp=(a[7],a[8])
    current_dead=dead
    current_reset=(prev_dead is not None and prev_dead>0 and dead==0
                   and pos==(76,90) and hp==(0,0))
    if dead>0:dead_frames+=1
    if prev_dead==0 and dead>0:
     deaths+=1;first_death_frame=fnum
    if current_reset:
     confirmed_resets+=1
     if first_death_frame is not None:
      dead_spans.append(fnum-first_death_frame)
     first_death_frame=None
    if prev_dead==0 and dead==0 and prev_hp is not None and not current_reset:
     for i in (0,1):
      if prev_hp[i]>hp[i]:
       hits+=1
       if hp[i]==0:kills+=1
    if prev_player is not None and pos!=prev_player and dead==0 and not current_reset:
     movement_frames+=1
    if dead==0:seen_player_positions.add(pos)
    prev_player=pos;prev_dead=dead;prev_hp=hp
   except (ValueError,IndexError):pass
  elif line.startswith("THECABIN_ACTION_STATE,"):
   try:
    a=[int(v) for v in line.strip().split(",")[1:]]
    if len(a)!=7:continue
    _,d0,d1,c0,c1,tip0,tip1=a
    door=(d0,d1);cut=(c0,c1)
    if not current_reset and current_dead==0:
     if prev_door is not None:
      door_closes+=sum(1 for i in (0,1) if prev_door[i]==1 and door[i]==0)
     if prev_cut is not None:
      cuts+=sum(1 for i in (0,1) if prev_cut[i]==255 and cut[i]!=255)
    prev_door=door;prev_cut=cut
   except (ValueError,IndexError):pass
if first_death_frame is not None:
 dead_spans.append(fnum-first_death_frame)
video_name="TheCabin_5min_AKTA_Stella_spelning_60fps.mp4"
meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
  "format=duration,size:stream=width,height,avg_frame_rate,nb_frames","-of","json",str(out/video_name)],text=True))
dead_frac=dead_frames/max(1,frames)
report={
 "rom_sha256":(out/"ROM_SHA256.txt").read_text().split()[0],
 "video":meta,
 "real_tia_frames":frames,
 "scanlines":dict(sorted(scans.items())),
 "death_episodes_observed":deaths,
 "confirmed_game_resets":confirmed_resets,
 "f2_keypresses":actions["RESET_F2_HELD"],
 "maximum_dead_period_frames":max(dead_spans,default=0),
 "fraction_frames_dead":round(dead_frac,4),
 "active_movement_frames":movement_frames,
 "distinct_living_player_positions":len(seen_player_positions),
 "monster_damage_events":hits,
 "monster_kills":kills,
 "actual_door_closures":door_closes,
 "actual_vine_cuts":cuts,
 "attempts":dict(attempts),
 "method":"Original F6 ROM in compiled Stella 6.7.1; read-only RAM/TIA telemetry and real X11 keys, one continuous 60fps X11 recording"
}
(out/"evidence.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
lines=[
 "# The Cabin - 5 minuter obruten verklig Stella-spelning",
 "",
 "Video: "+meta["format"]["duration"]+" sekunder, "+meta["streams"][0]["avg_frame_rate"]+" FPS, "+str(meta["streams"][0]["nb_frames"])+" videobilder.",
 "ROM-SHA256: "+report["rom_sha256"],
 "Äkta TIA-bildrutor: "+str(frames)+". Scanline-fördelning: "+str(report["scanlines"]),
 "Dödsperioder: "+str(deaths)+". Verifierade omstarter i emulerat RAM: "+str(confirmed_resets)+".",
 "F2-tangenttryck: "+str(report["f2_keypresses"])+". Längsta dödstid: "+str(report["maximum_dead_period_frames"])+" bildrutor.",
 "Andel tid i dödstillstånd: "+str(round(dead_frac*100,1))+"%. Flyttade bildrutor: "+str(movement_frames)+".",
 "Bekräftade monsterskador: "+str(hits)+", monsterdöd: "+str(kills)+".",
 "Bekräftade dörrstängningar: "+str(door_closes)+". Bekräftade rankkapningar: "+str(cuts)+".",
 "",
 "Styrförsök, inte automatiskt bevis för träff:",
 *["- "+k+": "+str(v) for k,v in sorted(attempts.items())],
 "",
 "Monsterkill eller dörrstängning räknas inte när ett konsol-RESET rensar tillstånden."
]
(out/"RESULTAT.md").write_text("\n".join(lines)+"\n")
print("\n".join(lines),flush=True)
assert frames>10000, "too few genuine Stella TIA frames"
assert float(meta["format"]["duration"])>=299, "short video"
assert movement_frames>500, "autoplayer did not control enough visible movement"
assert dead_frac<.35, "too much dead game time; RESET unreliable"
assert max(dead_spans,default=0)<180, "an individual death persisted too long"
assert confirmed_resets>0, "F2 never produced an independently observed game reset"
