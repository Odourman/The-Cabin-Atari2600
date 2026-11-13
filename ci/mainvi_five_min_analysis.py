#!/usr/bin/env python3
"""Evidence summary of the exact ROM run; distinguishes attempts from hits."""
import csv, json, subprocess, sys
from collections import Counter
from pathlib import Path
out=Path(sys.argv[1])
trace=out/"tia-state.log"
events=list(csv.DictReader((out/"actual-input-events.csv").open()))
reset=[x for x in events if x["action"]=="RESET_F2"]
attempts=Counter(x["comment"] for x in events if x["action"].startswith("direction:"))
scans=Counter()
frames=0
deaths=0
hits=0
kills=0
door_closes=0
cuts=0
prev_dead=None
prev_hp=None
prev_door=None
prev_cut=None
current_dead=0
current_frame=0
first_warning=[]
with trace.open(errors="replace") as f:
 for line in f:
  line=line.strip()
  if line.startswith("THECABIN_TIA_FRAME,"):
   try:
    _,fr,scan=line.split(",")
    frames+=1
    scans[int(scan)]+=1
   except ValueError: continue
  elif line.startswith("THECABIN_FRAME_STATE,"):
   try:
    a=[int(v) for v in line.split(",")[1:]]
    if len(a)!=15:continue
    current_frame=a[0]; current_dead=a[1]
    hp=(a[7],a[8])
    if prev_dead==0 and current_dead==1:deaths+=1
    if prev_hp is not None and current_dead==0:
     for i in (0,1):
      if 0<hp[i]<prev_hp[i]:hits+=1
      elif hp[i]==0 and prev_hp[i]>0:
       hits+=1;kills+=1
    prev_dead=current_dead;prev_hp=hp
   except (ValueError,IndexError):continue
  elif line.startswith("THECABIN_ACTION_STATE,"):
   try:
    a=[int(v) for v in line.split(",")[1:]]
    if len(a)!=7:continue
    _,d0,d1,c0,c1,tip0,tip1=a
    door=(d0,d1); cut=(c0,c1)
    if prev_door is not None and not current_dead:
     door_closes+=sum(1 for i in (0,1) if prev_door[i]==1 and door[i]==0)
    if prev_cut is not None and not current_dead:
     cuts+=sum(1 for i in (0,1) if prev_cut[i]==255 and cut[i]!=255)
    prev_door=door;prev_cut=cut
   except (ValueError,IndexError):continue
meta=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration,size:stream=width,height,avg_frame_rate,nb_frames","-of","json",str(out/"TheCabin_5min_AKTA_Stella_spelning_60fps.mp4")],text=True)
video=json.loads(meta)
report={
 "rom_sha256":(out/"ROM_SHA256.txt").read_text().split()[0],
 "video":video,
 "real_tia_frames":frames,
 "tia_scanlines":dict(sorted(scans.items())),
 "death_transitions_observed":deaths,
 "actual_f2_reset_keypresses":len(reset),
 "monster_hp_reductions_observed":hits,
 "monster_kills_observed":kills,
 "door_closed_transitions_observed":door_closes,
 "vine_cut_transitions_observed":cuts,
 "controller_attempts":dict(sorted(attempts.items())),
 "method":"Real Stella 6.7.1, read-only telemetry; real X11 joystick/FIRE/F2 keys and uncut FFmpeg x11grab capture"
}
(out/"evidence.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
lines=[
 "# THE CABIN - 5 minuter verklig Stella-spelning",
 "",
 "ROM-SHA256: "+report["rom_sha256"],
 "Video: "+str(video["format"].get("duration"))+" sekunder. "+str(video["streams"][0].get("avg_frame_rate"))+" FPS.",
 "TIA-bildrutor: "+str(frames),
 "Skanningslinjer: "+str(report["tia_scanlines"]),
 "Dödsfall (RAM-status 0 -> 1): "+str(deaths),
 "Faktiska F2-RESET-tryck: "+str(len(reset)),
 "Monsterskador observerade: "+str(hits),
 "Monster dödade: "+str(kills),
 "Dörrstängningar observerade: "+str(door_closes),
 "Rankkapningar observerade: "+str(cuts),
 "",
 "Kontrollförsök (inte bevis för träff):",
 *["- "+str(k)+": "+str(v) for k,v in sorted(attempts.items())],
 "",
 "Denna inspelning använder riktig F6-ROM i riktig Stella-emulator.",
 "Inga skärmbilder eller sekvenser är syntetiskt återskapade.",
 "Händelser som inte räknats ovan är inte bekräftade i spelet."
]
(out/"RESULTAT.md").write_text("\n".join(lines)+"\n")
print("\n".join(lines),flush=True)
assert frames>10000, "Unexpectedly few Stella TIA frames"
assert float(video["format"]["duration"])>=299, "Capture shorter than 5 minutes"
