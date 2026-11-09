#!/usr/bin/env python3
"""MAIN VI: three independent natural X11 Right KEYDOWN/KEYUP trials.

An unchanged, SHA-pinned full F6 game is launched fresh for each trial in
real Stella 6.7.1. Only xdotool sends input. A temporary Stella build records
read-only PlayerX/Dead once per native TIA frame. No ROM/RIOT injection.

The script records the actual native frame nearest each xdotool call; the
latency therefore measures end-to-end control responsiveness, NOT the
internal SDL event-dispatch timestamp. The independent analyzer is separate.
"""
from pathlib import Path
from mainvi_video_state_fields import NAMES
import json,os,subprocess,sys,time

ROM=Path(sys.argv[1]).resolve()
STELLA=Path(sys.argv[2]).resolve()
OUT=Path(sys.argv[3]).resolve()
OUT.mkdir(parents=True,exist_ok=True)
EXPECTED="23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5"
assert ROM.exists() and STELLA.exists()
import hashlib
assert hashlib.sha256(ROM.read_bytes()).hexdigest()==EXPECTED
assert len(ROM.read_bytes())==16384

def command(*args,timeout=4,check=True):
    r=subprocess.run(args,capture_output=True,text=True,timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(args)}: rc={r.returncode} {r.stderr[:300]}")
    return r.stdout.strip()

def state_at(path):
    if not path.exists():return None
    rows=path.read_text(errors="replace").splitlines()
    for line in reversed(rows):
        if not line.startswith("THECABIN_VIDEO_STATE,"):continue
        try:
            v=list(map(int,line.split(",")[1:]))
            if len(v)==len(NAMES)+1:
                return {"frame":v[0],**dict(zip(NAMES,v[1:]))}
        except ValueError:pass
    return None

def run_trial(i):
    path=OUT / f"trial_{i:02d}"
    path.mkdir(exist_ok=True)
    native=path/"native-tia-riot-frames.log"
    host=path/"host-input-events.json"
    event_log=[]
    proc=None
    stdout=None
    stderr=None
    began=time.monotonic()
    error=None
    wid=None
    def event(kind,**data):
        q={"event":kind,"wall_s":round(time.monotonic()-began,4),
           "native_state_at_call":state_at(native),**data}
        event_log.append(q)
        return q
    try:
        env=os.environ.copy()
        env.update({"SDL_VIDEODRIVER":"x11","SDL_AUDIODRIVER":"dummy",
                    "THECABIN_TIA_TRACE":"1","THECABIN_PACE_MONSTER_TEST":"1"})
        stdout=(path/"stella-stdout.log").open("w")
        stderr=native.open("w")
        proc=subprocess.Popen(
            [str(STELLA),"-fullscreen","1","-vsync","0","-speed","100",
             "-turbo","0","-video","software","-autopause","0",
             "-plr.stats","1","-bs","F6","-audio.enabled","0",str(ROM)],
            stdout=stdout,stderr=stderr,env=env)
        deadline=time.monotonic()+6.5
        while time.monotonic()<deadline:
            if proc.poll() is not None:
                raise RuntimeError(f"Stella exited early, rc={proc.returncode}")
            windows=command("xdotool","search","--onlyvisible","--pid",str(proc.pid),
                            check=False).splitlines()
            if windows and state_at(native):
                wid=windows[-1];break
            time.sleep(.025)
        if not wid:raise RuntimeError("No visible Stella window + native frame within 6.5s")
        # Guarantee all injected XTEST key events address Stella, not a terminal.
        # Xvfb has NO EWMH window manager: windowactivate fails with
        # "_NET_ACTIVE_WINDOW unsupported" before any key can be sent.
        # XSetInputFocus via windowfocus works directly on mapped X11 windows.
        command("xdotool","windowfocus","--sync",wid,timeout=4)
        focus=command("xdotool","getwindowfocus")
        event("window_focused",window_id=wid,focused_id=focus,
              focus_matches=(int(focus)==int(wid)))
        if int(focus)!=int(wid):
            raise RuntimeError("X11 keyboard focus is not the Stella game window")
        base=state_at(native)
        event("baseline",frame=base["frame"],x=base["player_x"],
              y=base["player_y"],dead=base["dead"])
        if base["dead"]!=0 or (base["player_x"],base["player_y"])!=(76,90):
            raise RuntimeError(f"Game not at same live starting position: {base['player_x']},{base['player_y']} dead={base['dead']}")
        # Single, controlled, ordinary keyboard interaction.
        event("right_keydown_sent")
        command("xdotool","keydown","Right")
        event("right_keydown_returned")
        time.sleep(.300)
        event("right_keyup_sent")
        command("xdotool","keyup","Right")
        event("right_keyup_returned")
        # Observe 0.9 seconds after release; do not inject resets or more keys.
        time.sleep(.900)
        state=state_at(native)
        event("post_release",last_frame=state["frame"] if state else None,
              last_x=state["player_x"] if state else None,
              dead=state["dead"] if state else None)
    except Exception as exc:
        error=str(exc)
        event("controller_error",message=error)
    finally:
        # Always release on errors too; the game and its binary are untouched.
        try:command("xdotool","keyup","Right",check=False)
        except Exception:pass
        if proc is not None:
            proc.kill()
            try:proc.wait(timeout=4)
            except subprocess.TimeoutExpired:proc.terminate()
        if stdout:stdout.close()
        if stderr:stderr.close()
        host.write_text(json.dumps({"trial":i,"error":error,"events":event_log},
                                   indent=2)+"\n")
    return {"trial":i,"host_error":error,
            "raw_log":str(native.relative_to(OUT)),
            "host_events":str(host.relative_to(OUT)),
            "raw_bytes":native.stat().st_size if native.exists() else 0}

summary={"scope":"X11 keyboard control -> real Stella 6.7.1 -> native game PlayerX",
 "rom_sha256":EXPECTED,
 "trials":[run_trial(i) for i in range(1,4)],
 "no_ram_injection":True,
 "note":"Three fresh power-on ROM processes; no resets; one Right keydown/up per process."}
(OUT/"orchestrator-report.json").write_text(json.dumps(summary,indent=2)+"\n")
print(json.dumps(summary,indent=2))
# Regardless of host failures, allow independent analyzer to produce an honest FAIL.
