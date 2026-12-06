#!/usr/bin/env python3
"""New independent checker; fail closed on missing receipts, frames or native samples."""
from pathlib import Path
import gzip,hashlib,struct,sys,json,collections,itertools
N=int(sys.argv[1]); lane=sys.argv[2]; E=Path("evidence")
def sha(x): return hashlib.sha256(x).hexdigest()
def scan(d,rom,record):
    assert (d/"loaded.bin").read_bytes()==(E/(rom+".bin")).read_bytes()
    receipt=d/("input.bin" if record else "receipt.bin")
    assert receipt.read_bytes()==(E/"original/input.bin").read_bytes()
    out=[];stack={};markers={};fixtures=[];poll=[];tia=[];audio=[];visible=[];bank=[];calls=0;clatches={};active=0;dual=0;spawns=0;prev=[0,0];errors=[]
    with gzip.open(d/"tia.log.gz","rt") as f:
        for l in f:
            s=l.strip().split(",");t=s[0]
            if t=="CABIN_FRAME":
                i,lines=int(s[1]),int(s[2]); r=bytes.fromhex(s[3])
                if i>N:break
                assert len(r)==128 and i==len(out)+1
                if i>1 and lines!=262:errors.append([i,"scanlines",lines])
                if i>3:
                    if len(poll)!=2:errors.append([i,"poll-count",len(poll)])
                    else:
                        v,o=poll
                        if v[2]!=64 or o[2]!=64 or v[0]>=o[0] or v[3]&128 or o[3]&128:errors.append([i,"timer",v,o])
                        if v[1]>2600:errors.append([i,"VB",v[1]])
                        if o[1]>2150:errors.append([i,"OS",o[1]])
                    if len(visible)!=1:errors.append([i,"visible-count",len(visible)])
                    if r[64] and not r[65]:
                        active+=1;dual+=int(bool(r[69] and r[70]))
                        spawns+=sum(not p and bool(q) for p,q in zip(prev,r[69:71]))
                    prev=list(r[69:71])
                out.append((lines,r[:117],tuple(poll),tuple(tia),tuple(audio),tuple(visible),tuple(bank)))
                poll=[];tia=[];audio=[];visible=[];bank=[]
            elif t=="HEALTH_TIMINT":poll.append(tuple(map(int,s[1:])))
            elif t=="VERIFY_TIA_UPDATED":tia.append(tuple(map(int,s[1:])))
            elif t=="CABIN_AUDIO":audio.append(tuple(s[1:]))
            elif t=="GR_VISIBLE":visible.append(bytes.fromhex(s[1])[:117])
            elif t=="QUAL_BANK":bank.append(int(s[3]))
            elif t=="QUAL_HRECT":calls+=1
            elif t=="CABIN_CLATCH":clatches[int(s[1])]=tuple(map(int,s[2:]))
            elif t=="SAFE_STACK":stack[int(s[1])]=int(s[2])
            elif t in ("CABIN_INPUT_COMPLETE","CABIN_GZIP_COMPLETE","CABIN_MASK_COMPLETE"):markers[t]=len(out)
            elif t=="CABIN_FIXTURE":fixtures.append(int(s[1]))
            elif t in ("SAFE_FORBIDDEN_READ","SAFE_SCRATCH_READ_BEFORE_WRITE","CABIN_INPUT_MISMATCH","CABIN_INPUT_REPLAY_TRAILING_BYTES"):
                errors.append([len(out),t,l.strip()])
    assert len(out)==N and all(markers.get(k)==N for k in ("CABIN_INPUT_COMPLETE","CABIN_GZIP_COMPLETE","CABIN_MASK_COMPLETE")), (d,len(out),markers)
    assert set(stack)==set(clatches)==set(range(1,N+1))
    assert fixtures==([11] if lane=="diag" else []),(d,fixtures)
    stackmax=max(255-v for i,v in stack.items() if i>3)
    if stackmax>11:errors.append(["stack",stackmax])
    assert all(0<=v<=255 for v in stack.values())
    # Video capture is an exact native indexed framebuffer, not SDL presentation.
    frames=[];masks=[];metas=[]
    with gzip.open(d/"native-frames.gz","rb") as f, gzip.open(d/"p1-mask.gz","rb") as m:
        assert f.read(4)==struct.pack("<I",51200)
        for i in range(1,N+1):
            ident,cy,sample=struct.unpack("<QQQ",f.read(24))
            assert ident==i==struct.unpack("<Q",m.read(8))[0]
            raw=f.read(51200);mask=m.read(51200)
            assert len(raw)==len(mask)==51200 and set(mask)<={0,1}
            if metas:
                if cy-metas[-1][0]!=19912 or sample-metas[-1][1]!=524:errors.append([i,"frame-period",cy-metas[-1][0],sample-metas[-1][1]])
            metas.append((cy,sample));frames.append(sha(raw));masks.append(sha(mask))
        assert not f.read(1) and not m.read(1)
    pcm=(d/"native-audio.s16").read_bytes()
    sample=metas[-1][1];assert len(pcm)>=sample*2 and len(pcm)%2==0
    pcm=pcm[:sample*2]
    stats=dict(frames=N,active_frames=active,both_alive_frames=dual,arrivals=spawns,hrect_calls=calls,stack_max=stackmax,
        vb_max=max(q[2][0][1] for q in out[3:] if len(q[2])==2),
        os_max=max(q[2][1][1] for q in out[3:] if len(q[2])==2),
        raster_histogram=dict(collections.Counter(q[0] for q in out)),pcm_samples=sample,pcm_sha256=sha(pcm),errors=errors,fixtures=fixtures)
    return dict(rows=out,frames=frames,masks=masks,metas=metas,pcm=pcm,clatches=clatches,stats=stats)
a=scan(E/"original","base",True)
b=scan(E/"candidate","h5",False)
c=scan(E/"repeat","base",False)
def compare(a,b):
    ca=collections.Counter();first={};writes=0;vis=0;aud=0; regs=collections.Counter(); offsets=collections.Counter(); orderdiff=0
    for i,(x,y) in enumerate(zip(a["rows"],b["rows"]),1):
        for j,k in ((0,"lines"),(1,"nonstack_ram"),(3,"TIA_write_sequence_and_time"),(4,"audio_writes"),(5,"visible_RAM"),(6,"bank_sequence")):
            if x[j]!=y[j]:ca[k]+=1;first.setdefault(k,i)
        if x[3]!=y[3]:
            if len(x[3])!=len(y[3]) or any(t[1:]!=u[1:] for t,u in zip(x[3],y[3])): orderdiff+=1
            for t,u in zip(x[3],y[3]):
                if t!=u:
                    regs[str(t[1:])]+=1
                    offsets[str(u[0]-t[0])]+=1
        writes+=len(x[3]);aud+=len(x[4]);vis+=len(x[5])
    for key in ("frames","masks","metas"):
        for i,(x,y) in enumerate(zip(a[key],b[key]),1):
            if x!=y:ca[key]+=1;first.setdefault(key,i)
    for i in a["clatches"]:
        if a["clatches"][i]!=b["clatches"][i]:ca["collision_latches"]+=1;first.setdefault("collision_latches",i)
    aa,bb=a["pcm"],b["pcm"]
    diff=sum(x!=y for x,y in itertools.zip_longest(struct.iter_unpack("<h",aa),struct.iter_unpack("<h",bb)))
    if diff:ca["PCM_samples"]=diff
    return dict(tia_register_tuples=dict(regs),tia_offsets=dict(offsets),tia_order_diff_frames=orderdiff,differences=dict(ca),first_difference=first,tia_writes=writes,audio_writes=aud,visible_checkpoints=vis,pcm_samples_equal=(len(aa)==len(bb) and diff==0))
same=compare(a,c); cross=compare(a,b)
reset_names=sorted(p.name for p in (E/"original").glob("reset-*.bin"))
assert reset_names
resetdiff=[n for n in reset_names if not (E/"original"/n).read_bytes()==(E/"candidate"/n).read_bytes()==(E/"repeat"/n).read_bytes()]
# Explicit negative controls: deliberately changed copies are NOT new ROM/emulator captures.
import copy
neg=dict(a);neg["pcm"]=bytes([a["pcm"][0]^1])+a["pcm"][1:];assert compare(a,neg)["differences"].get("PCM_samples")==1
neg=dict(a);neg["frames"]=list(a["frames"]);neg["frames"][0]="bad";assert compare(a,neg)["differences"].get("frames")==1
# Baseline may exceed conservative OS bound in deliberately injected diagnostic.
bad_base=[e for e in a["stats"]["errors"] if not (lane=="diag" and len(e)>=3 and e[1]=="OS")]
good=not (bad_base or b["stats"]["errors"] or same["differences"] or cross["differences"] or resetdiff)
result=dict(lane=lane,original=a["stats"],candidate=b["stats"],repeat=c["stats"],same_rom_repeat=same,cross_rom=cross,reset_state_diffs=resetdiff,negative_controls="PASS",qualified=good)
(E/"result.json").write_text(json.dumps(result,indent=2))
print("NATIVE_RESULT",json.dumps(result,separators=(",",":")),flush=True)
assert good, "Native qualification failed; raw evidence retained"
