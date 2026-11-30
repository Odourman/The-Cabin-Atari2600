"""Frame-feedback controller: target body cuts, then deliberately capture/escape."""
import sys,time,subprocess,json,re,collections,os,csv
from pathlib import Path
trace,sym,win,catalog,out=sys.argv[1:]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
paths=json.loads(Path(catalog).read_text())['paths']
D=[(1,0,'Right'),(-1,0,'Left'),(0,1,'Down'),(0,-1,'Up')]
keys=set()
def apply(new):
    global keys
    for k in keys-new:subprocess.run(['xdotool','keyup',k],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for k in new-keys:subprocess.run(['xdotool','keydown',k],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    keys=new
def latest():
    try:
        with open(trace,'rb') as f:
            f.seek(0,2);f.seek(max(0,f.tell()-32768));d=f.read()
        l=[l for l in d.splitlines() if l.startswith(b'CABIN_FRAME,') and len(l.split(b',')[-1])==256][-1]
        n,sc,h=l.split(b',')[1:];return int(n),int(sc),bytes.fromhex(h.decode())
    except (OSError,ValueError,IndexError):return None
def v(r,k,i=0):return r[S[k]+i]
def bfs(start,goals,occupied):
    queue=collections.deque([(start,None)]);seen={start}
    while queue:
        p,first=queue.popleft()
        if p in goals:return first
        for dx,dy,k in D:
            q=p[0]+dx,p[1]+dy
            if 0<=q[0]<26 and 0<=q[1]<13 and q not in seen and q not in occupied:seen.add(q);queue.append((q,first or k))
    return None
subprocess.run(['xdotool','windowfocus',win],check=False)
start=time.monotonic();pressed_at=0;release_at=0;last_cuts=0
with open(out,'w',newline='') as f:
    w=csv.writer(f);w.writerow(['sec','frame','scanlines','keys','girl','lens','bases','cuts','switches','growth','captured','edges','prevfire'])
    try:
        while time.monotonic()-start<float(os.getenv('CABIN_SECONDS','45')):
            st=latest()
            if not st:time.sleep(.03);continue
            n,sc,r=st;elapsed=time.monotonic()-start
            g=(v(r,'GirlX'),v(r,'GirlY'));lens=[v(r,'Length',i) for i in range(2)];bases=[v(r,'Base',i)//16 for i in range(2)]
            p=[list(map(tuple,paths[bases[i]][:lens[i]])) for i in range(2)]
            occupied=set(p[0]+p[1]);new=set();cuts=v(r,'Cuts')
            if v(r,'Captured'):
                if 'space' in keys:
                    if n-pressed_at>=18 and v(r,'PrevFire'):release_at=n
                    else:new={'space'}
                elif n-release_at>=5 and not v(r,'PrevFire'):new={'space'};pressed_at=n
            elif elapsed>7:
                owner=cuts%2;chain=p[owner]
                if len(chain)<4:chain=max(p,key=len)
                if len(chain)>=2:
                    # First two cuts target non-tip cells and retain a prefix.
                    target=chain[-1] if cuts>=2 else chain[min(2,len(chain)-2)]
                    goals={(target[0]-dx,target[1]-dy):k for dx,dy,k in D if 0<=target[0]-dx<26 and 0<=target[1]-dy<13 and (target[0]-dx,target[1]-dy) not in occupied}
                    if g in goals:
                        new={goals[g]}
                        if cuts<2:new.add('space')
                    else:
                        k=bfs(g,goals,occupied)
                        if k:new={k}
            apply(new);w.writerow([round(elapsed,3),n,sc,'+'.join(sorted(new)),g,lens,bases,cuts,v(r,'Switches'),v(r,'Growth'),v(r,'Captured'),v(r,'Edges'),v(r,'PrevFire')]);f.flush()
            time.sleep(.035)
    finally:apply(set())
