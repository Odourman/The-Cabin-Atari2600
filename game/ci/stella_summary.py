"""Summarize real complete Stella frames, not injected states or a timing model."""
import re,json,collections,sys
from pathlib import Path
trace,sym,out=sys.argv[1:]
symbols={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
def get(r,n,i=0):return r[symbols[n]+i]
frames=[]
for l in Path(trace).read_text(errors='replace').splitlines():
    if l.startswith('CABIN_FRAME,'):
        _,n,sc,ram=l.split(',')
        frames.append((int(n),int(sc),bytes.fromhex(ram)))
assert len(frames)>300,'too few actual Stella frames'
active=[(n,sc,r) for n,sc,r in frames[2:] if get(r,'Dead')==0]
st={'total_frames':len(frames),'active_frames':len(active),'all_scanlines':dict(collections.Counter(sc for _,sc,r in frames[2:])),'active_scanlines':dict(collections.Counter(sc for _,sc,r in active)),'active_non262':sum(sc!=262 for _,sc,r in active),'both_monsters':sum(get(r,'HP')>0 and get(r,'HP',1)>0 for _,sc,r in active),'both_tips':sum(get(r,'TipId')!=255 and get(r,'TipId',1)!=255 for _,sc,r in active),'both_monsters_and_tips':sum(get(r,'HP')>0 and get(r,'HP',1)>0 and get(r,'TipId')!=255 and get(r,'TipId',1)!=255 for _,sc,r in active),'swing_frames':sum(get(r,'Swing')>0 for _,sc,r in active),'capture_frames':sum(get(r,'Captured')>0 for _,sc,r in active),'dead_frames':sum(get(r,'Dead')>0 for _,sc,r in frames[2:]),'position_count':len({(get(r,'PlayerX'),get(r,'PlayerY')) for _,sc,r in active}),'scope':'actual X11 inputs; measured Stella TIA frames, active includes reset-held frames; not all functions covered'}
counts=[sum(x.bit_count() for x in r[symbols['VineMap']:symbols['VineMap']+27]) for _,_,r in frames]
st['max_vine_cells']=max(counts)
st['nonreset_map_decrease_frames']=sum(counts[i]<counts[i-1] and get(frames[i][2],'Dead')==0 and get(frames[i-1][2],'Dead')==0 and counts[i]>0 for i in range(3,len(frames)))
st['map_increase_frames']=sum(counts[i]>counts[i-1] for i in range(3,len(frames)))
st['normal_timing_pass']=st['active_non262']==0
print(json.dumps(st,indent=2));Path(out).write_text(json.dumps(st,indent=2)+'\n')
