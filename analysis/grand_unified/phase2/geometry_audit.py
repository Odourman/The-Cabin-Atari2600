from pathlib import Path
import gzip,struct,numpy as np,hashlib,collections,json,sys,concurrent.futures,os
D=Path(__file__).resolve().parent
N=97*89
# Only complete marker and exact readbacks permit a fixture count. Frame number i+11 corresponds to record i.
def audit(aim,phase):
 p=D/'runs'/f'geom_a{aim}_s{phase}';fixture=D/'geometry'/f'a{aim}_s{phase}.bin'
 if not (p/'complete.marker').exists() or not(p/'run.json').exists():return None
 assert (p/'loaded.bin').read_bytes()==(D/'reference/fullgame/build/TheCabin_NTSC_F6.bin').read_bytes()
 expected=fixture.read_bytes();actual=bytearray();visible=[];frame=0;bad=[];maxvb=maxos=stack=0;poll=[];vis=None;records=[]
 with gzip.open(p/'tia.log.gz','rb') as f:
  for l in f:
   if l.startswith(b'H5_FIXTURE_READBACK,'):
    q=l.strip().split(b',');i=int(q[1]);assert i==11+len(actual)//117;actual.extend(bytes.fromhex(q[2].decode()))
   elif l.startswith(b'GR_VISIBLE,'):vis=bytes.fromhex(l.strip().split(b',')[1].decode())
   elif l.startswith(b'HEALTH_TIMINT,'):poll.append(tuple(map(int,l.split(b',')[1:])))
   elif l.startswith(b'SAFE_STACK,'):stack=max(stack,255-int(l.split(b',')[2]))
   elif l.startswith(b'CABIN_FRAME,'):
    _,j,sc,raw=l.strip().split(b',');j=int(j);assert j==frame+1;frame=j
    if j>=11:
     assert vis is not None
     if int(sc)!=262 or len(poll)!=2 or any(x[3]&128 or x[2]!=64 or x[1]>cap for x,cap in zip(poll,[2600,2150])):bad.append([j,int(sc),poll])
     if len(poll)==2:maxvb=max(maxvb,poll[0][1]);maxos=max(maxos,poll[1][1])
     # render ink $9D, mask $E2, P1 pointer $E0/$E1 and logical swing and player origin
     visible.append([vis[0x9d-128],vis[0xe2-128],vis[0xe0-128],vis[0xe1-128],vis[0xdd-128],vis[0x8c-128],vis[0x8d-128],vis[0x90-128]])
    poll=[];vis=None
    if j==N+10:break
 assert actual==expected and len(visible)==N and frame==N+10,(aim,phase,len(visible),len(actual))
 arr=np.array(visible,dtype='u1');assert np.all(arr[:,4]==phase) and np.all(arr[:,5]==np.tile(np.arange(97),89)) and np.all(arr[:,6]==np.repeat(np.arange(89),97));c=collections.Counter();empties=[];occluded=[];dig=bytearray();pixels=np.zeros((N,3),dtype=np.uint16)
 with gzip.open(p/'native-frames.gz','rb') as f,gzip.open(p/'p1-mask.gz','rb') as m:
  assert struct.unpack('<I',f.read(4))[0]==51200
  for i in range(1,N+11):
   md=struct.unpack('<QQQ',f.read(24));v=f.read(51200);mi=struct.unpack('<Q',m.read(8))[0];k=m.read(51200);assert md[0]==mi==i and len(v)==len(k)==51200
   if i<11:continue
   j=i-11;v0=np.frombuffer(v,'u1');k0=np.frombuffer(k,'u1')!=0;maskn=int(k0.sum());white=int((k0&(v0==12)).sum());black=int((k0&(v0==0)).sum());pixels[j]=(maskn,white,black);ink=int(arr[j,0]);x=j%97;y=j//97
   c['axe_selected']+=ink==12;c['nonaxe_selected']+=ink!=12
   if ink==12:
    if maskn==0:empties.append([x,y,aim,phase]);c['axe_mask_empty']+=1
    elif white==0:occluded.append([x,y,aim,phase,maskn]);c['axe_white_empty_mask_nonzero']+=1
    else:c['axe_visible']+=1
   elif maskn==0:c['nonaxe_mask_empty']+=1
   dig.extend(hashlib.sha256(k).digest());dig.extend(hashlib.sha256(np.packbits(k0&(v0==12)).tobytes()).digest())
  assert not f.read(1) and not m.read(1)
 (p/'geom_masks.sha256.bin').write_bytes(dig);np.save(p/'geom_pixels.npy',pixels);np.save(p/'geom_visible.npy',arr)
 r=dict(aim=aim,phase=phase,readbacks=N,counts=dict(c),empty=empties,occluded=occluded,maxvb=maxvb,maxos=maxos,max_stack=stack,errors=bad,mask_and_white_digest=hashlib.sha256(dig).hexdigest());(p/'geom_audit.json').write_text(json.dumps(r,indent=2));return r
if __name__=='__main__':
 out=[]
 for aim in range(8):
  for phase in range(1,7):
   p=D/'runs'/f'geom_a{aim}_s{phase}';r=p/'geom_audit.json'
   if r.exists():q=json.loads(r.read_text())
   else:q=audit(aim,phase)
   if q:
    out.append(q);print(aim,phase,q['counts'],q['maxvb'],q['maxos'],len(q['errors']),flush=True)
 (D/'geometry_audit.json').write_text(json.dumps(out,indent=2));print('TOTAL',sum(q['readbacks'] for q in out),collections.Counter({k:sum(q['counts'].get(k,0) for q in out) for k in set().union(*(q['counts'].keys() for q in out))}),flush=True)
