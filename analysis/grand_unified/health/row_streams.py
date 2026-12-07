"""Exact bounded compression alternatives. No decoder or ROM changes."""
import model as m,json,collections,numpy as np
from pathlib import Path
D=Path(__file__).parent;R=m.ROM;S=m.S;F=D/'gfx/source/fullgame';O=D/'results'
c=json.load(open(F/'catalog.json'));codes={tuple(v):i for i,v in enumerate(c['spans'])};p=[[],[]]
for k,path in enumerate(c['paths']):
 for length in range(len(path)+1):
  row=[]
  for y in range(2,11):
   x=[a for a,b in path[:length] if b==y];row.append(codes[min(x),max(x)] if x else 0)
  p[k//8].append(row)
a,b=map(np.array,p);masks=np.array([[R[S[0][f'Mask{i}']-0xf000+j] for i in range(4)] for j in range(150)],dtype='u1');stack=np.stack([masks[a[:,r,None]]|masks[b[None,:,r]] for r in range(9)],axis=2)
res=[];worst={};allhist=collections.defaultdict(collections.Counter)
for door in range(4):
 x=stack.copy();start=2+16*door;x[:,:,:,0]|=np.frombuffer(R[S[0]['WallLeft']-0xf000+start:S[0]['WallLeft']-0xf000+start+9],dtype='u1');x[:,:,:,2]|=np.frombuffer(R[S[0]['WallRightCode']-0xf000+start:S[0]['WallRightCode']-0xf000+start+9],dtype='u1');diff=x[:,:,1:]!=x[:,:,:-1];runs=1+np.any(diff,axis=3).sum(axis=2);rle=5*runs;delta=8+diff.sum(axis=(2,3)) # 4 initial values, 8 four-bit change masks, then new bytes
 # Exact shared-row word with 9 bytes for index + dictionary; fixed local dictionary per pair.
 # DP: segment each 9-row stream into raw or repeated blocks, byte header plus data; vectorized costs.
 N=x.shape[:2];dp=np.zeros((*N,10),dtype='u1');dp[:,:,0]=0
 for j in range(1,10):
  vals=[]
  for i in range(j):
   vals.append(dp[:,:,i]+1+4*(j-i))
   same=np.all(x[:,:,i:j]==x[:,:,i:i+1],axis=(2,3));vals.append(np.where(same,dp[:,:,i]+5,255))
  dp[:,:,j]=np.minimum.reduce(vals)
 adaptive=np.minimum(37,dp[:,:,9]+1) # one mode byte + either 36 raw or DP packets
 for name,y in [('RLE',rle),('delta_nibbles',delta),('DP_packets',dp[:,:,9]),('adaptive_raw_or_DP',adaptive)]:
  count=collections.Counter(map(int,y.ravel()));allhist[name].update(count);i,j=np.unravel_index(y.argmax(),N);worst.setdefault(name,[]).append(dict(door=door,upper_prefix=i,lower_prefix=j,bytes=int(y[i,j]),rows=x[i,j].tolist()))
 res.append(dict(door=door,pairs=int(np.prod(N)),rle_max=int(rle.max()),delta_max=int(delta.max()),dp_max=int(dp[:,:,9].max())))
# Test exact compression/decompression on worst cases, and all 4*118272 through vectorized recurrence.
summary={k:dict(min=min(h),max=max(h),mean=sum(x*n for x,n in h.items())/sum(h.values()),count=sum(h.values()),hist=dict(sorted(h.items()))) for k,h in allhist.items()}
# Dynamic pointer direct page nonoverlap bound, 16-row support exact. Exhaust all offsets in 83..156.
poses=[R[S[0][f'Sprite{i}']-0xf000:S[0][f'Sprite{i}']-0xf000+16] for i in (5,6,12)];feasible=[];tests=0
for u in range(3):
 for v in range(u+1,3):
  for i in range(83,157):
   for j in range(83,157):
    tests+=1;ad={i+k:(poses[u][k] if 0<=k<16 else 0) for k in range(-83,100)};ok=all(j+k not in ad or ad[j+k]==(poses[v][k] if 0<=k<16 else 0) for k in range(-83,100))
    if ok:feasible.append([u,v,i,j])
result=dict(per_door=res,schemes=summary,worst=worst,paired_pose_page_placement_trials=tests,feasible_distinct_pose_placements=feasible,assumptions='All catalog prefixes independent, all 4 door combinations, no assertion natural reachability. Raw 36 bytes, adaptive mode header extra. DP packets are representation cost only, decoder not built. Pointer page placement assumes zero guard for full relative range [-83,99], no page crossing.')
(O/'row_streams.json').write_text(json.dumps(result,indent=2,default=int));print(json.dumps({k:v for k,v in result.items() if k!='worst'},indent=2))
