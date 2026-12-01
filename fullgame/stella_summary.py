import sys,json,re,collections
from pathlib import Path
trace,sym,out=sys.argv[1:]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
def v(r,k,i=0):return r[S[k]+i]
f=[]
for l in Path(trace).read_text(errors='replace').splitlines():
    if l.startswith('CABIN_FRAME,'):
        _,n,s,h=l.split(',');f.append((int(n),int(s),bytes.fromhex(h)))
assert len(f)>500
a=f[3:];active=[(n,s,r) for n,s,r in a if not v(r,'Dead') and v(r,'InitFlag')]
def count(k):return sum(v(r,k)>0 for _,s,r in active)
strict=[(n,s,r) for i,(n,s,r) in enumerate(a) if i and not v(r,'Dead') and v(r,'InitFlag') and v(r,'Tick')==((v(a[i-1][2],'Tick')+1)&255)]
d={'strict_active_frames':len(strict),'difficulty_strict_frames':dict(collections.Counter((v(r,'ObjectFlip')>>6)&1 for _,s,r in strict)),'total_frames':len(f),'active_frames':len(active),'dead_frames':sum(v(r,'Dead')>0 for _,s,r in a),'scanlines':dict(collections.Counter(s for _,s,r in a)),'non262':sum(s!=262 for _,s,r in a),'active_non262':sum(s!=262 for _,s,r in active),'both_monsters':sum(v(r,'HP')>0 and v(r,'HP',1)>0 for _,s,r in active),'both_vines':sum(v(r,'Length')>0 and v(r,'Length',1)>0 for _,s,r in active),'swing_frames':count('Swing'),'damage_frames':sum(v(r,'VineDamage')>0 or v(r,'VineDamage',1)>0 for _,s,r in active),'max_cells':max(v(r,'Length')+v(r,'Length',1) for _,s,r in a),'positions':len({(v(r,'GirlX'),v(r,'GirlY')) for _,s,r in active}),'max_survival_seconds':max(60*v(r,'MinBin')+v(r,'SecBin') for _,s,r in a),'resets_after_death':sum(v(a[i-1][2],'Dead')>0 and not v(a[i][2],'Dead') for i in range(1,len(a))),'cut_events':0,'growth_events':0,'kill_events':0,'door_close_events':0,'rank_hits':0,'monster_hits':0,'occupancy':dict(collections.Counter(int(v(r,'HP')>0)+int(v(r,'HP',1)>0) for _,s,r in strict)),'scope':'actual Stella frames, first 3 excluded; strict_active requires advancing Tick and alive state'}
for i in range(1,len(a)):
    prev=a[i-1][2];cur=a[i][2]
    if v(cur,'Tick')!=((v(prev,'Tick')+1)&255):continue
    for o in (0,1):
        if v(prev,'Length',o)>0 and v(cur,'Length',o)==0:
            n=v(prev,'Length',o);k='destroyed_length_1' if n==1 else 'destroyed_length_2_8' if n<=8 else 'destroyed_length_9_20' if n<=20 else 'destroyed_length_21plus'
            d[k]=d.get(k,0)+1
    d['cut_events']+=(v(cur,'Cuts')-v(prev,'Cuts'))%256
    d['growth_events']+=(v(cur,'Growth')-v(prev,'Growth'))%256
    for j in (0,1):
        d['kill_events']+=v(prev,'HP',j)>0 and v(cur,'HP',j)==0
        d['door_close_events']+=v(prev,'DoorOpen',j)>0 and v(cur,'DoorOpen',j)==0
    d['rank_hits']+=(v(cur,'VineHits')-v(prev,'VineHits'))%256
    d['monster_hits']+=(v(cur,'MonsterHits')-v(prev,'MonsterHits'))%256
d['aim_frames']=dict(collections.Counter(v(r,'Aim') for _,s,r in strict))
d['swing_aim_frames']=dict(collections.Counter(v(r,'SwingAim') for _,s,r in strict if v(r,'Swing')))
d['rank_length_hist']=dict(collections.Counter(v(r,'Length',i) for _,s,r in strict for i in (0,1)))
print(json.dumps(d,indent=2));Path(out).write_text(json.dumps(d,indent=2)+'\n')
