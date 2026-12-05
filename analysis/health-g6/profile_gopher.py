"""Decode TV/CPU instruction traces from native_p0.py. No RAM/ROM writes."""
import csv,gzip,json,re,sys
from collections import Counter
from pathlib import Path
bins=Path(sys.argv[1]); traces=Path(sys.argv[2])
rom=[(bins/f'bank{i}.bin').read_bytes() for i in range(4)]
symbols=[{k:int(v,16) for k,v in re.findall(r'^(\w+)\s+([0-9a-f]{4})',(bins/f'bank{i}.sym').read_text(),re.M)} for i in range(4)]
watch={
  0: ('WaitBlank','AfterLogic','Position','PrepareWideObject','PreparePointers','PrepRows'),
  1: ('RectService','CutService','Grow','SyncTip','Logic','CLService','CLCheck','CLBodyLoop','GetRow'),
  2: ('CollisionService','BodyCheck','ContactService','CLService','BottomBand'),
  3: ('Game','GameLive','UpdateSound','ClockTick','MoveGirl','GRSweep','MonsterStep','MonsterAdvance','Chase','EnterMonster','SelectRender','CLDoorFast','DoorTouch','Contact','FireSampled','Attack','PlaySfx','WaitOver','ObjectSelect')
}
labels={(b,symbols[b][key]):key for b,keys in watch.items() for key in keys if key in symbols[b]}
def trace(log):
    out=[]
    raw=log.read_text()
    lengths=[int(m) for m in re.findall(r'total: (\d+)',raw)]
    def offset(fr):
        if fr<=0: return 0
        return sum(lengths[:fr])*228
    bank=0
    for line in raw.splitlines():
        if m:=re.match(r'FR=(\d+) SL=(\d+) CL=(-?\d+)',line):
            frame,row,clock=map(int,m.groups())
            tick=offset(frame)+row*228+clock+68
        if m:=re.match(r'PC=([0-9a-f]{4}) A=([a-f0-9]{2}) X=([a-f0-9]{2}) Y=([a-f0-9]{2}) SP=([a-f0-9]{2})',line):
            pc,a,x,y,sp=(int(v,16) for v in m.groups())
            if not 0xf000<=pc<=0xffff:
                continue
            at=pc-0xf000
            opcode=rom[bank][at]
            out.append((frame,row,clock,tick,bank,pc,opcode,a,x,y,sp))
            if opcode==0xad and at<4094:
                l,h=rom[bank][at+1:at+3]
                if h==0xff and 0xf6<=l<=0xf9:
                    bank=l-0xf6
    return out
def phase(rows,start,finish):
    a=rows[start]
    z=rows[finish]
    cnt=Counter()
    for i in range(start,finish):
        now=rows[i]
        after=rows[i+1]
        cnt[now[4]]+=(after[3]-now[3])//3
    calls=[]
    for i in range(start,finish):
        r=rows[i]
        key=labels.get((r[4],r[5]))
        if not key:
            continue
        if r[-1]<255:
            # Standard JSR or its tail JMP: the encompassing call ends
            # when SP goes back above its value at entry.
            end=next((k for k in range(i+1,finish+1) if rows[k][-1]>r[-1]),None)
            if end:
                calls.append(dict(routine=key,bank=r[4],pc=f'{r[5]:04X}',cycles=(rows[end][3]-r[3])//3,ordinal=i-start,sp=r[-1],actor=r[8]))
    return dict(cycles=(z[3]-a[3])//3,start=a,first_poll_completed=z,
                per_bank=cnt,subroutines=calls,stack_high_water=255-min(r[-1] for r in rows[start:finish+1]))
def analyse(p):
    rows=trace(p)
    starts={}
    ps=[]
    reads=[]
    for i,r in enumerate(rows):
        frm,_,_,_,b,pc,_,a,*_=r
        if (b,pc) in [(0,0xf037),(2,0xfdac),(3,0xf7fe)] and a in (35,43):
            name='vblank' if a==43 else 'overscan'
            starts[name]=i
        if (b,pc) in [(0,0xff11),(3,0xf636)]:
            name='vblank' if b==0 else 'overscan'
            if name in starts:
                j=starts.pop(name)
                if i>j:
                    q=phase(rows,j,i)
                    q.update(frame=frm,phase=name,first_poll_value=a,timeout=bool(a&128))
                    ps.append(q)
        if b==3 and pc in (0xf11f,0xf127):
            reads.append(dict(frame=frm,pc=f'{pc:04X}',a=a,fire_released=bool(a&128)))
    with gzip.open(p.with_suffix('.instructions.csv.gz'),'wt',newline='') as f:
        w=csv.writer(f)
        w.writerow(('frame','line','clock_from_visible_left','clock_from_frame','bank','pc','opcode','a','x','y','sp'))
        w.writerows(rows)
    return dict(phases=ps,input_reads=reads,raster=[int(m) for m in re.findall('total: (\\d+)',p.read_text())])
result={p.stem:analyse(p) for p in sorted(traces.glob('*.log'))}
(traces/'results.json').write_text(json.dumps(result,indent=2))
for k,v in result.items():
    print(k,[(x['frame'],x['phase'],x['cycles'],x['first_poll_value']) for x in v['phases']],v['raster'])
