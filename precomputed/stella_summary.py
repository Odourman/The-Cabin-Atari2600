import sys,json,re,collections
from pathlib import Path
trace,sym,out=sys.argv[1:]
S={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',Path(sym).read_text(),re.M)}
f=[]
for l in Path(trace).read_text(errors='replace').splitlines():
    if l.startswith('CABIN_FRAME,'):
        _,n,s,h=l.split(',');f.append((int(n),int(s),bytes.fromhex(h)))
assert len(f)>500
def v(r,k,i=0):return r[S[k]+i]
a=f[3:]
d={'total_frames':len(f),'normal_frames':len(a),'scanlines':dict(collections.Counter(s for _,s,r in a)),'non262':sum(s!=262 for _,s,r in a),'cuts':max(v(r,'Cuts') for _,s,r in a),'switches':max(v(r,'Switches') for _,s,r in a),'growth':max(v(r,'Growth') for _,s,r in a),'capture_frames':sum(v(r,'Captured')!=0 for _,s,r in a),'both_vines':sum(v(r,'Length')>0 and v(r,'Length',1)>0 for _,s,r in a),'max_cells':max(v(r,'Length')+v(r,'Length',1) for _,s,r in a),'girl_positions':len({(v(r,'GirlX'),v(r,'GirlY')) for _,s,r in a}),'monster_positions':len({(v(r,'MonX'),v(r,'MonY')) for _,s,r in a}),'scope':'actual Stella joystick/FIRE, prototype, first 3 frames excluded'}
print(json.dumps(d,indent=2));Path(out).write_text(json.dumps(d,indent=2)+'\n')
