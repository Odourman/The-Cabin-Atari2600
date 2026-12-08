import json,numpy as np,sys
from pathlib import Path
D=Path(__file__).resolve().parent
c=json.loads((D/'../restore/fullgame/catalog.json').read_text())
art=[[56,60,60,24,60,90,90,24,60,126,36,36],[12,12,12,12,16,16,60,60,48,48,56,56,36,36,36,36],[12,12,12,12,16,16,60,60,48,48,16,16,16,16,24,24],[7,7,255,255,255,255,7,7]]
def sprite(data,x,y,scale):
 a=np.zeros((320,160),bool)
 for i,v in enumerate(data):
  for bit in range(8):
   if v & (128>>bit):a[y+i,x+bit*scale:x+(bit+1)*scale]=True
 return a
girl=sprite(art[0],79,103,1); actors=[sprite(art[1],48,94,2),sprite(art[2],112,104,2),sprite(art[3],87,105,1)]
# P1's double-width origin has an observed +1 clock from nominal x=47/111.
# Origin calibration is explicit; independent shape bytes below are H1 art.
summary={}; prefix_data={}
for i,path in enumerate(c['paths']):
 for length in range(len(path)+1):
  prefix_data[i,length]=set(map(tuple,path[:length]))
# Verify catalogue threshold pairs have no common cell. Include empty prefixes.
pairs=overlaps=0;maxjoint=0
for u in range(8):
 for d in range(8,16):
  q=c['thresholds'][u*8+d-8]
  for l,kmax in enumerate(q):
   for k in range(kmax+1):
    pairs+=1; maxjoint=max(maxjoint,l+k);overlaps+=bool(prefix_data[u,l]&prefix_data[d,k])
summary['catalog']={'paths':16,'nonempty_prefixes':sum(c['lengths']),'including_empty':sum(c['lengths'])+16,'threshold_pairs':pairs,'cell_overlap_pairs':overlaps,'max_total':maxjoint,'max_upper':max(c['lengths'][:8]),'max_lower':max(c['lengths'][8:])}
for v in ['a','c']:
 p=D/(v+'5-native');r=json.loads((p/'ram.json').read_text()); f=np.load(p/'frames.npy',mmap_mode='r'); m=np.load(p/'p1.npy',mmap_mode='r'); counts=set(); green=adj=err=girlerr=actorerr=tiperr=cuts=illegal=0; prev=None; phases=[0,0,0]; maxlens=[0,0]; lengths=set()
 for i,(_,n,h) in enumerate(r):
  if n!=262:continue
  q=bytes.fromhex(h);u,d=q[0]//16,q[1]//16;l,k=q[2:4];counts.update([(u,l),(d,k)]);lengths.add((u,d,l,k)); maxlens=[max(l,maxlens[0]),max(k,maxlens[1])]; illegal+=k>c['thresholds'][u*8+d-8][l]; exp=np.zeros((320,160),bool)
  for j,(path,L) in enumerate([(u,l),(d,k)]):
   for x,y in c['paths'][path][:L]:exp[59+y*8:min(59+y*8+8,159),28+x*4:32+x*4]=True
   if L:
    x,y=c['paths'][path][L-1]; tiperr+=q[4+j]!=path*16+y; rowxs=[a for a,b in c['paths'][path][:L] if b==y]; tiperr+=c['spans'][q[6+j]]!=[min(rowxs),max(rowxs)]
   else:tiperr+=q[6+j]!=0
  if v=='a':exp[59:159:2]=False
  exp &= ~(m[i].astype(bool)|(f[i]==30)); got=f[i]==198; err+=np.count_nonzero(got^exp);green+=int(got.sum());adj+=int((got[:-1]&got[1:]).sum()); ph=q[15];phases[ph]+=1; girlerr+=np.count_nonzero((f[i]==30)^girl);actorerr+=np.count_nonzero(m[i].astype(bool)^actors[ph]);
  if prev and prev[0:2]==(u,d) and (l,k)==(0,0) and sum(prev[2:])>0:cuts+=1
  prev=(u,d,l,k)
 summary[v]={'mature':sum(phases),'nonempty_prefixes':len([x for x in counts if x[1]>0]),'unique_joint_states':len(lengths),'cuts':cuts,'green_pixels':green,'vertical_adjacencies':adj,'rank_xor':int(err),'girl_xor':int(girlerr),'actor_xor':int(actorerr),'tip_row_or_span_errors':int(tiperr),'illegal_pairs':int(illegal),'max_lengths':maxlens,'phase_counts':phases,'raster':json.loads((p/'scan.json').read_text())}
print(json.dumps(summary,indent=2));(D/'audit.json').write_text(json.dumps(summary,indent=2)+'\n')
