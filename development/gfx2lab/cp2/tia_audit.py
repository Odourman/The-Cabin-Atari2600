import gzip,collections,sys,json,itertools
from pathlib import Path
D=Path(__file__).parent
# Absolute timing audit from observed log (not a hardware/WCET claim).
def frames(p):
 ev=[];vb=None;vbc=None;vis=None
 for l in gzip.open(Path(p)/'tia.log.gz','rb'):
  t=l.rstrip().split(b',');k=t[0]
  if k==b'VERIFY_TIA_UPDATED':ev.append(tuple(map(int,t[1:5])))
  elif k==b'CABIN_BLANK' and t[1]==b'0':vb=int(t[2]);vbc=int(t[3]);
  elif k==b'GR_VISIBLE':vis=bytes.fromhex(t[1].decode())
  elif k==b'CABIN_FRAME':
   idx=int(t[1]);yield idx,vb,vbc,vis,ev;ev=[];vb=None;vbc=None;vis=None

def calc(p,q):
 hist=collections.Counter();deltas=collections.Counter();patterns=collections.Counter();off=collections.Counter();cross=collections.Counter();audio=collections.Counter();examples=[]
 for (i,t,cl,v,e),(j,u,cu,w,f) in itertools.zip_longest(frames(p),frames(q)):
  assert i==j
  if i<=3:continue
  assert t==u and cl==cu and v==w
  # Relative to start of the first visible scanline, using actual beam clocks.
  def convert(x):return collections.Counter((r,val,(cy-t+cl//3)//76,hc) for r,val,cy,hc in x if r!=2)
  a,b=convert(e),convert(f);m=a-b;n=b-a
  for z,c in m.items():deltas['removed',z[0],z[2]]+=c
  for z,c in n.items():deltas['added',z[0],z[2]]+=c
  for z,c in (m+n).items():
   if z[0] in (0x15,0x16,0x17,0x18,0x19,0x1a):audio[z[0]]+=c
  for reg,val,line,hc in b:
   if 60<=line<=180 and reg in (8,13,14,15,27,28):hist[line,reg,hc]+=b[reg,val,line,hc]
  # Record only nonzero deltas per line, grouped by same register.
  for line in sorted({z[2] for z in m}|{z[2] for z in n}):
   changed=tuple(sorted({z[0] for z in m if z[2]==line}|{z[0] for z in n if z[2]==line}));patterns[line,changed]+=1
   if line not in {82+8*k+2*j for k in range(9) for j in range(3)}:
    for z,c in m.items():
     if z[2]==line:off['removed',line,z[0],z[3]]+=c
    for z,c in n.items():
     if z[2]==line:off['added',line,z[0],z[3]]+=c
 result={'patterns':[[l,list(r),n] for (l,r),n in sorted(patterns.items())],'outside_assumed_modified_lines':[[*k,v] for k,v in sorted(off.items())],'audio_register_deltas':dict(audio),'candidate_visible_register_beam_clock_sets':[[l,r,sorted({hc for ll,rr,hc in hist if ll==l and rr==r})] for l,r in sorted({(l,r) for l,r,hc in hist})]}
 (D/'tia_audit.json').write_text(json.dumps(result,indent=2));print('patterns',result['patterns']);print('outside',result['outside_assumed_modified_lines']);print('audio',result['audio_register_deltas'])
if __name__=='__main__':calc(sys.argv[1],sys.argv[2])
