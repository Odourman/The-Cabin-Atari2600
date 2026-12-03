import csv,json,os,pathlib,signal,subprocess,sys,time
root=pathlib.Path("recovery"); root.mkdir(exist_ok=True)
rom=str(pathlib.Path("fullgame/build/TheCabin_NTSC_F6.bin").resolve())
def frames(p):
    rows=[]
    for line in p.read_text(errors="replace").splitlines():
        if line.startswith("CABIN_FRAME,"):
            t=line.split(",")
            if len(t)==4 and len(t[3])==256:
                rows.append((int(t[1]),int(t[2]),bytes.fromhex(t[3])))
    return rows
def run(name,kind):
    d=root/name; d.mkdir(exist_ok=True)
    env=dict(os.environ,THECABIN_TIA_TRACE="1",SDL_VIDEODRIVER="x11",SDL_AUDIODRIVER="dummy")
    start=time.monotonic(); events=[]; failure=None
    with (d/"tia.log").open("wb") as err,(d/"stdout").open("wb") as out:
        p=subprocess.Popen([os.environ["STELLA"],"-fullscreen","0","-vsync","0","-speed","4.0","-turbo","0","-video","software","-autopause","0","-plr.stats","0","-bs","F6","-ld","B","-audio.enabled","0",rom],stderr=err,stdout=out,env=env)
        try:
            win=None
            while time.monotonic()-start<20:
                q=subprocess.run(["xdotool","search","--onlyvisible","--pid",str(p.pid)],capture_output=True,text=True)
                if q.stdout.strip():win=q.stdout.splitlines()[-1];break
                assert p.poll() is None
                time.sleep(.05)
            assert win
            subprocess.run(["xdotool","windowfocus",win],check=True)
            def until(pred):
                end=time.monotonic()+80
                while time.monotonic()<end:
                    assert p.poll() is None
                    fs=frames(d/"tia.log")
                    if fs and pred(fs[-1]):return fs[-1]
                    time.sleep(.015)
                raise RuntimeError("timeout")
            def key(act,k,window=False):
                pre=frames(d/"tia.log")[-1]
                cmd=["xdotool",act]+(["--window",win] if window else [])+[k]
                subprocess.run(cmd,check=True)
                post=frames(d/"tia.log")[-1]
                events.append(dict(action=act,key=k,targeted=window,before=pre[0],after=post[0],pre_dead=pre[2][65],pre_init=pre[2][64],time=time.monotonic()-start))
                (d/"events.json").write_text(json.dumps(events,indent=2))
                return post[0]
            until(lambda f:f[0]>=60)
            if kind=="targeted":
                n=key("keydown","Right",True);until(lambda f:f[0]>=n+120);key("keyup","Right",True)
            if kind=="live":
                until(lambda f:f[2][64] and f[2][65]==0)
                n=key("keydown","F2");until(lambda f:f[0]>=n+8);key("keyup","F2")
            if kind=="over":
                until(lambda f:f[2][65]>=72)
                n=key("keydown","F2");until(lambda f:f[0]>=n+8);key("keyup","F2")
            if kind=="global":
                n=key("keydown","Right");until(lambda f:f[0]>=n+120);key("keyup","Right")
            n=frames(d/"tia.log")[-1][0]
            until(lambda f:f[0]>=max(360,n+180))
        except Exception as e:
            failure=repr(e)
        finally:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=10)
                except subprocess.TimeoutExpired:p.kill();p.wait(timeout=10)
            err.flush();out.flush()
    fs=frames(d/"tia.log")
    bad=[dict(frame=n,lines=sc,init=b[64],dead=b[65],tick=b[22],rand=b[21]) for n,sc,b in fs if sc!=262]
    resets=[n for (pn,ps,pb),(n,sc,b) in zip(fs,fs[1:]) if pb[64] and not b[64]]
    live_reinit=[n for (pn,ps,pb),(n,sc,b) in zip(fs,fs[1:]) if pb[64] and b[64] and pb[22]>2 and b[22]==0]
    cycles=[int(l.split(",")[2]) for l in (d/"tia.log").read_text().splitlines() if l.startswith(("CABIN_SYNC,","CABIN_BLANK,"))]
    rollbacks=[(i,x,y) for i,(x,y) in enumerate(zip(cycles,cycles[1:])) if y<x]
    report=dict(name=name,frames=len(fs),first=fs[0][0] if fs else None,last=fs[-1][0] if fs else None,non262=bad,init_drop=resets,possible_round_reinit=live_reinit,cycle_rollbacks=rollbacks,events=events,exception=failure,distinct_positions=len({b[12:14] for _,_,b in fs}),returncode=p.returncode)
    (d/"summary.json").write_text(json.dumps(report,indent=2)); print(json.dumps(report),flush=True)
    return report
reports=[run(n,k) for n,k in [("idle","idle"),("targeted_right","targeted"),("global_right","global"),("live_reset","live"),("gameover_reset","over")]]
(root/"summary.json").write_text(json.dumps(reports,indent=2))
assert all(r["exception"] is None and r["frames"]>300 for r in reports)
# No discard: report all startup, powercycle and reset anomalies. Gate non-startup separately.
assert all(not any(x["frame"]!=1 for x in r["non262"]) for r in reports), "nonstartup raster anomaly retained"
