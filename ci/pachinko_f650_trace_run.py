#!/usr/bin/env python3
"""Re-run genuine immutable F6 ROM with controlled boot RNG, verify old f650.

First select a starting RAM RNG byte from historical (frame 1 Rand=78)
candidate predecessors. Match BOTH full game-RNG and observed world-state
fingerprints for frames 1..648 before treating PC/cycle trace as causal
evidence for the historical AGGRESSIVE_07 f650 case.

Raw logs and all diagnostic comparisons preserved on success or failure.
"""
from pathlib import Path
import collections, hashlib, json, os, subprocess, sys

rom, stella, out = [Path(a).resolve() for a in sys.argv[1:4]]
out.mkdir(parents=True, exist_ok=True)
EXPECTED_ROM="23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5"
EXPECTED_RNG_647="3f2399834c6731efa9b8674b6bd4adc1fb33aba515c5665131c425a936ebdae3"
EXPECTED_RNG_648="223a573d2d48daa193f4a23851e8dd97a96aeda73fd47df39db6a48979f2f2f3"
EXPECTED_WORLD_647="4a38c05eb70c67fa0668e8334246d57d8975e26f0ed2378e9a2584fc840f95c8"
EXPECTED_WORLD_648="44efd8a58969ffefda0407d4c3bd687f37fb9fb50c7f17566a7c5f06bf88220f"
maincols="frame scanlines swcha fire x y dead swing previous_fire hp0 hp1 timer0 timer1 tick".split()
popcols="frame rand door0 door1 monsterx0 monsterx1 monstery0 monstery1 tip0 tip1 captured minute second cut0 cut1 swing".split()
pccols="frame cycles pc bank a x y sp timervalue divider subtimer flags lastcycle setcycle rand captured cut1 tip1 dir1 run1 growtimer1".split()

def parse(path,pc=False):
    main,pop,pcs={}, {}, []
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("PACHINKO_FRAME,"):
            try:
                values=[int(x) for x in line.strip().split(",")[1:]]
                if len(values)==len(maincols):main[values[0]]=dict(zip(maincols,values))
            except ValueError: pass
        elif line.startswith("PACHINKO_POP_FRAME,"):
            try:
                values=[int(x) for x in line.strip().split(",")[1:]]
                if len(values)==len(popcols):pop[values[0]]=dict(zip(popcols,values))
            except ValueError: pass
        elif pc and line.startswith("PACHINKO_PC,"):
            try:
                values=line.strip().split(",")[1:]
                values[2]=int(values[2],16)
                values=[int(v) for v in values]
                if len(values)==len(pccols):pcs.append(dict(zip(pccols,values)))
            except ValueError: pass
    return main,pop,pcs

def fingerprint(main,pop,end):
    if not all(f in main and f in pop for f in range(1,end+1)):return {},None
    rng=''.join(f"{f}:{pop[f]['rand']}\n" for f in range(1,end+1))
    world=''.join(
        f"{f}:{pop[f]['rand']}:{main[f]['x']}:{main[f]['y']}:"
        f"{pop[f]['door0']}:{pop[f]['door1']}:{pop[f]['tip1']}:"
        f"{pop[f]['captured']}:{pop[f]['minute']}:{pop[f]['cut1']}:"
        f"{pop[f]['swing']}\n" for f in range(1,end+1))
    return {"rng":hashlib.sha256(rng.encode()).hexdigest(),
            "world":hashlib.sha256(world.encode()).hexdigest()}, {
            "f1_rand":pop[1]["rand"],
            "f647_rand":pop[647]["rand"] if 647 in pop else None,
            "f648_rand":pop[648]["rand"] if 648 in pop else None,
            "f649_rand":pop[649]["rand"] if 649 in pop else None,
            "f650_rand":pop[650]["rand"] if 650 in pop else None,
            "f650_lines":main.get(650,{}).get("scanlines")
            }

def launch(name,seed,trace=False,suppress_fire=False):
    h=hashlib.sha256(rom.read_bytes()).hexdigest()
    if h!=EXPECTED_ROM or rom.stat().st_size!=16384:
        raise RuntimeError("ROM SHA mismatch before "+name)
    logfile=out/(name+".stderr.log")
    command=[
        str(stella),"-fullscreen","1","-vsync","0","-speed","100",
        "-turbo","0","-video","software","-autopause","0",
        "-plr.ramrandom","0","-bs","F6","-audio.enabled","0",str(rom)]
    env=dict(os.environ, SDL_VIDEODRIVER="x11",SDL_AUDIODRIVER="dummy",
             PACHINKO_CASE="POP_AGGRESSIVE",PACHINKO_SEED="2026111007",
             PACHINKO_STOP_FRAME="660",PACHINKO_DIAG_BOOT_RAND=str(seed),
             LC_ALL="C")
    if trace:env["PACHINKO_TRACE_PC"]="1"
    if suppress_fire:env["PACHINKO_DIAG_SKIP_FIRE"]="1"
    try:
        with logfile.open("wb") as e:
            proc=subprocess.run(command,stdout=subprocess.DEVNULL,stderr=e,env=env,timeout=35)
        rc=proc.returncode
    except subprocess.TimeoutExpired:
        rc=124
    m,p,pcs=parse(logfile,pc=trace)
    fp647,refs647=fingerprint(m,p,647)
    fp648,refs648=fingerprint(m,p,648)
    rows={str(f):{**m.get(f,{}),**p.get(f,{})} for f in range(645,653)}
    result={"trial":name,"boot_seed":seed,"trace":trace,"suppress_fire_648_650":suppress_fire,
        "sha_rom":h,"exit":rc,"frames":len(m),"popframes":len(p),
        "rng_647":fp647.get("rng"),"world_647":fp647.get("world"),
        "rng_648":fp648.get("rng"),"world_648":fp648.get("world"),
        "matches_historical_rng_through_647":fp647.get("rng")==EXPECTED_RNG_647,
        "matches_historical_world_through_647":fp647.get("world")==EXPECTED_WORLD_647,
        "matches_historical_rng_through_648":fp648.get("rng")==EXPECTED_RNG_648,
        "matches_historical_world_through_648":fp648.get("world")==EXPECTED_WORLD_648,
        "expected_old_648":refs648,"frames_645_652":rows,
        "first_frame_rand":p.get(1,{}).get("rand"),"sampled_cpu_instructions":len(pcs),
        "raw_log":logfile.name,"raw_log_sha256":hashlib.sha256(logfile.read_bytes()).hexdigest()}
    print(name,"f1",result["first_frame_rand"],"f650",m.get(650,{}).get("scanlines"),
          "match_rng648",result["matches_historical_rng_through_648"],
          "match_world648",result["matches_historical_world_through_648"],
          "pc_trace",len(pcs),flush=True)
    return result,pcs

results=[]
selected=None
for seed in (180,1,90,45,2,4,8,16):
    record,_=launch("seed_probe_"+str(seed),seed)
    results.append(record)
    if record["matches_historical_world_through_648"]:
        selected=seed;break

if selected is None:
    final={"status":"REPLAY_NOT_MATCHED","proven":"raw historical f650 = 268 scanlines",
       "limitation":"none of tested controlled boot RNG seeds reproduced complete observed RNG and world state to f648",
       "trials":results}
else:
    baseline,basepc=launch("exact_seed_replay",selected,trace=True)
    results.append(baseline)
    alternative,altpc=launch("same_seed_suppress_third_FIRE",selected,trace=True,suppress_fire=True)
    results.append(alternative)
    def summarize_cpu(rows):
        result={}
        for entry,nxt in zip(rows,rows[1:]):
            if entry["frame"]!=nxt["frame"]:continue
            frame=str(entry["frame"])
            rec=result.setdefault(frame,{"by_bank":{},"pc_entries":0,"timer_reads":0,
               "retract_at_F74E":[],"capture_at_F8A7":[],"axe_at_F7DF":[],"last_pc":None})
            dt=nxt["cycles"]-entry["cycles"]
            bank=str(entry["bank"])
            rec["by_bank"][bank]=rec["by_bank"].get(bank,0)+max(0,dt)
            rec["pc_entries"]+=1
            rec["last_pc"]="%04X"%entry["pc"]
            if entry["bank"]==2 and entry["pc"]==0xF74E:
                rec["retract_at_F74E"].append({"cycle":entry["cycles"],"sp":entry["sp"],
                   "timer":entry["timervalue"],"timer_last_cycle":entry["lastcycle"],
                   "cut1":entry["cut1"],"tip1":entry["tip1"],"rand":entry["rand"]})
            if entry["bank"]==2 and entry["pc"]==0xF8A7:
                rec["capture_at_F8A7"].append({"cycle":entry["cycles"],"sp":entry["sp"]})
            if entry["bank"]==2 and entry["pc"]==0xF7DF:
                rec["axe_at_F7DF"].append({"cycle":entry["cycles"],"sp":entry["sp"]})
        return result
    final={"status":"MATCHED_AND_TRACED" if baseline["matches_historical_world_through_648"] and baseline["matches_historical_rng_through_648"] else "REPLAY_DIVERGED",
        "controlled_initial_Rand_seed":selected,
        "historical_verified_game_rng_hash_1_648":EXPECTED_RNG_648,
        "historical_verified_world_hash_1_648":EXPECTED_WORLD_648,
        "baseline_cpu_by_frame":summarize_cpu(basepc),
        "counterfactual_cpu_by_frame":summarize_cpu(altpc),
        "limitations":["boot RNG seed injected only before ROM reset into disposable emulator, no live RAM writes",
          "trace timer snapshot is raw timer internals, not a side-effectful INTIM read",
          "CPU trace cycle totals depend on Stella source implementation; compare with original scanline trace"],
        "trials":results}
(out/"f650_diagnostic_report.json").write_text(json.dumps(final,indent=2)+"\n")
print("FINAL",final["status"],"seed",selected,"trials",len(results),flush=True)
if final["status"]!="MATCHED_AND_TRACED":
    raise SystemExit(1)
