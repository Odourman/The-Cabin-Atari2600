#!/usr/bin/env python3
"""24 observed real-ROM, real Stella 6.7.1 sessions of up to ~11s.

Each trial has its own test-policy RNG seed. Profiles:
  RANDOM     open-loop deterministic motion + FIRE
  AGGRESSIVE open-loop frequent FIRE + motion
  AVOID      source-informed read-only RAM proximity escape policy
This is population input-through-real-TIA/RIOT, not human-player validation.
"""
from pathlib import Path
import collections,hashlib,json,os,subprocess,sys

rom,stella,out=map(lambda x:Path(x).resolve(),sys.argv[1:4])
out.mkdir(parents=True,exist_ok=True)
expected="23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5"
mainnames="frame scanlines swcha fire_pin_high x y dead swing previous_fire hp0 hp1 timer0 timer1 tick".split()
popnames="frame rand door0 door1 monsterx0 monsterx1 monstery0 monstery1 tip0 tip1 captured minute second cut0 cut1 swing".split()
entries=[]

def parse(log):
    main,extra={},{}
    with log.open(errors="replace") as fh:
        for l in fh:
            if l.startswith("PACHINKO_FRAME,"):
                try:
                    v=list(map(int,l.strip().split(",")[1:]))
                    if len(v)==len(mainnames):
                        main[v[0]]=dict(zip(mainnames,v))
                except ValueError: pass
            elif l.startswith("PACHINKO_POP_FRAME,"):
                try:
                    v=list(map(int,l.strip().split(",")[1:]))
                    if len(v)==len(popnames):
                        extra[v[0]]=dict(zip(popnames,v))
                except ValueError: pass
    return main,extra

for profile in ["RANDOM","AGGRESSIVE","AVOID"]:
    for i in range(1,9):
        name=f"{profile}_{i:02d}"
        seed=2026110900+{"RANDOM":0,"AGGRESSIVE":100,"AVOID":200}[profile]+i
        sha=hashlib.sha256(rom.read_bytes()).hexdigest()
        if sha!=expected or rom.stat().st_size!=16384:
            raise RuntimeError(f"ROM SHA mismatch before {name}")
        log=out/f"{name}.stderr.log"
        stdout=out/f"{name}.stdout.log"
        env=dict(os.environ,
            PACHINKO_CASE="POP_"+profile,
            PACHINKO_SEED=str(seed),
            PACHINKO_STOP_FRAME="660",
            SDL_VIDEODRIVER="x11", SDL_AUDIODRIVER="dummy", LC_ALL="C")
        cmd=[str(stella),"-fullscreen","1","-vsync","0","-speed","100",
             "-turbo","0","-video","software","-autopause","0",
             "-bs","F6","-audio.enabled","0",str(rom)]
        error=None
        try:
            with log.open("wb") as e,stdout.open("wb") as o:
                returncode=subprocess.run(cmd,stdout=o,stderr=e,env=env,timeout=35).returncode
        except subprocess.TimeoutExpired:
            returncode=124
            error="35s subprocess timeout"
        main,extra=parse(log)
        ordered=sorted(main.items())
        frame_numbers=[f for f,s in ordered]
        mismatch=[f for f,s in ordered if f not in extra]
        sane=(returncode==0 and len(main)>=650 and len(extra)==len(main)
              and not mismatch
              and all(b==a+1 for a,b in zip(frame_numbers,frame_numbers[1:]))
              and all(s["scanlines"]==262 for f,s in ordered if f>4))
        alive=[(f,s) for f,s in ordered if s["dead"]==0]
        first_death=next((f for f,s in ordered if s["dead"]!=0),None)
        arrivals={}
        door_openings={}
        for j in [0,1]:
            arrivals[f"monster{j}"]=next((f for f,s in ordered if s[f"hp{j}"]>0),None)
            prev=0
            opens=[]
            for f,s in ordered:
                now=extra[f][f"door{j}"] if f in extra else 0
                if now>0 and prev==0:opens.append(f)
                prev=now
            door_openings[f"door{j}"]=opens
        capture_frames=[f for f in frame_numbers if f in extra and extra[f]["captured"]!=0]
        first_capture=capture_frames[0] if capture_frames else None
        move_x=sum(abs(b["x"]-a["x"]) for (_,a),(_,b) in zip(alive,alive[1:]))
        move_y=sum(abs(b["y"]-a["y"]) for (_,a),(_,b) in zip(alive,alive[1:]))
        unique_positions=len({(s["x"],s["y"]) for _,s in alive})
        active=[s for f,s in ordered if 11<=f<=min(90,frame_numbers[-1])]
        pressed={
            "right":sum((s["swcha"]&0x80)==0 for s in active),
            "left":sum((s["swcha"]&0x40)==0 for s in active),
            "up":sum((s["swcha"]&0x10)==0 for s in active),
            "down":sum((s["swcha"]&0x20)==0 for s in active),
            "fire":sum(s["fire_pin_high"]==0 for s in active)
        }
        cause="not_applicable"
        if first_death is not None:
            s=main[first_death]
            e=extra.get(first_death,{})
            nearby=[]
            for j in [0,1]:
                if s[f"hp{j}"]>0 and f"monsterx{j}" in e:
                    if abs(s["x"]-e[f"monsterx{j}"])<8 and abs(s["y"]-e[f"monstery{j}"])<12:
                        nearby.append(j)
            cause=("monster_collision_compatible_"+",".join(map(str,nearby))
                  if nearby else "death_observed_cause_unconfirmed")
        rec={
            "trial":name,"profile":profile,
            "profile_information":"read_only_hidden_monster_RAM" if profile=="AVOID" else "open_loop_only",
            "test_policy_seed":seed,"ROM_SHA256":sha,
            "game_RNG_observed_frame10":extra.get(10,{}).get("rand"),
            "process_exit":returncode,"host_error":error,
            "status":"OBSERVED_ROM" if sane else "INCONCLUSIVE_INSTRUMENTATION",
            "native_frames":len(main),"last_frame":max(main,default=None),
            "initial":[main.get(10,{}).get("x"),main.get(10,{}).get("y")],
            "first_death_frame":first_death,
            "survival_seconds_observed":round((first_death or max(main,default=0))/60,3),
            "outcome":"death" if first_death else "time_censored",
            "death_cause_indicator":cause,
            "first_monster_HP_observations":arrivals,
            "door_opening_frames":door_openings,
            "first_capture_frame":first_capture,
            "capture_frames_total":len(capture_frames),
            "movement_abs_x_pixels":move_x,
            "movement_abs_y_pixels":move_y,
            "visited_unique_integer_positions":unique_positions,
            "input_lines_low_samples_frames11_90":pressed,
            "all_ntsc_after_boot":sane,
            "raw_log":log.name,
            "raw_log_sha256":hashlib.sha256(log.read_bytes()).hexdigest()
        }
        entries.append(rec)
        print(name,rec["status"],rec["outcome"],
              rec["survival_seconds_observed"],"s",
              "moves",move_x,move_y,"input",pressed,flush=True)
    (out/"checkpoint.json").write_text(json.dumps(entries,indent=2)+"\n")

aggregates={}
for profile in ("RANDOM","AGGRESSIVE","AVOID"):
    arr=[r for r in entries if r["profile"]==profile]
    aggregates[profile]={
        "real_rom_trials":len(arr),
        "observed_with_usable_frame_trace":sum(r["status"]=="OBSERVED_ROM" for r in arr),
        "death_count":sum(r["outcome"]=="death" for r in arr),
        "censored_at_time_limit":sum(r["outcome"]=="time_censored" for r in arr),
        "first_monster_observations":sum(any(x is not None for x in r["first_monster_HP_observations"].values()) for r in arr),
        "both_monsters_observed":sum(all(x is not None for x in r["first_monster_HP_observations"].values()) for r in arr),
        "capture_observed":sum(r["first_capture_frame"] is not None for r in arr),
        "mean_observed_survival_seconds":round(sum(r["survival_seconds_observed"] for r in arr)/len(arr),3)
    }

report={
  "status":"COMPLETE_OBSERVATIONAL" if len(entries)==24 and all(r["status"]=="OBSERVED_ROM" for r in entries) else "NEEDS_REVIEW",
  "trials":len(entries),
  "real_cartridge_emulation":True,
  "test_emulator":"Stella 6.7.1 temporary virtual read-side controller instrumentation",
  "exact_ROM_SHA256":expected,
  "input_population":"8 random open-loop + 8 aggressive open-loop + 8 avoidance RAM-informed",
  "profile_RNG":"separate deterministic test seed per trial, does not set or inject game's RNG",
  "caveat":"Game startup RNG may vary independently. These bots are not human testers; AVOID has explicit hidden RAM access.",
  "no_game_source_edits":True,
  "group_statistics":aggregates,
  "results":entries
}
(out/"population_report.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps({"status":report["status"],"trials":len(entries),"groups":aggregates},indent=2))
sys.exit(0 if report["status"]=="COMPLETE_OBSERVATIONAL" else 1)
