from pathlib import Path
import gzip,struct,collections,json,re,hashlib
D=Path(__file__).parent
S={k:int(a,16) for k,a in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',(D/'base1/fullgame/build/bank3.sym').read_text(),re.M)}
def get(r,k,i=0):return r[S[k]-128+i]
def transitions(a,b):
 tags=[]
 if a is None:return tags
 if get(a,'InitFlag') and get(b,'InitFlag') and not get(a,'Dead') and get(b,'Tick') in (get(a,'Tick'),(get(a,'Tick')+1)&255):
  for i in (0,1):
   if get(a,'HP',i)==0 and get(b,'HP',i)>0:tags.append('spawn'+str(i))
   if get(a,'HP',i)>0 and get(b,'HP',i)==0 and get(b,'Stun',i)>0:tags.append('kill'+str(i))
   if get(a,'DoorOpen',i) and not get(b,'DoorOpen',i):tags.append('door'+str(i))
  if (get(b,'VineHits')-get(a,'VineHits'))%256==1:tags.append('rank_hit')
  if (get(b,'MonsterHits')-get(a,'MonsterHits'))%256==1:tags.append('monster_hit')
  if get(a,'Dead')==0 and get(b,'Dead')==1:tags.append('girl_death')
 return tags
def frames(d,n):
 last=0;prev=None;visible=None;audio=[];out={};sound={};
 for l in gzip.open(d/'tia.log.gz','rt'):
  s=l.strip().split(',');t=s[0]
  if t=='GR_VISIBLE':visible=bytes.fromhex(s[1])
  if t=='CABIN_AUDIO':audio.append([s[1],int(s[2]),int(s[3])])
  if t=='CABIN_FRAME':
   i=int(s[1]);assert i==last+1;end=bytes.fromhex(s[3]);tags=transitions(prev,visible)+transitions(visible,end) if visible is not None and prev is not None else []
   out[i]={'tags':tags,'audio':audio,'prev_sound':{k:v for k,v in sound.items()}}
   for reg,val,cy in audio:sound[reg]=val
   out[i]['end_sound']=dict(sound);prev=end;visible=None;audio=[];last=i
   if last==n:break
 return out
out={}
for lane,n in [('A',6030),('B',6030),('REACHABLE',3665),('DIAG',14)]:
 p=D/'native'/lane;f,g=[frames(p/k,n) for k in ('original','candidate')];counts=collections.Counter();shifts=collections.Counter();sim=[];examples={};changed=[]
 for i in range(1,n+1):
  a,b=f[i],g[i];assert a['tags']==b['tags'] and a['end_sound']==b['end_sound'];assert [x[:2] for x in a['audio']]==[x[:2] for x in b['audio']]
  counts.update(a['tags']);dif=[(x,y,y[2]-x[2]) for x,y in zip(a['audio'],b['audio']) if x!=y]
  if dif:
   changed.append((i,a['tags'],dif));shifts.update(a['tags'])
  # Multiple effect-control/frequency pairs within same frame, not just periodic AUDV.
  effect=[x for x in a['audio'] if x[0] in ('AUDC0','AUDC1')]
  if len(effect)>1:sim.append({'frame':i,'tags':a['tags'],'effects':effect,'audio_a':a['audio'],'audio_b':b['audio']})
  for k in a['tags']:
   if k not in examples and any(x[0].startswith('AUDC') for x in a['audio']):examples[k]={'frame':i,'tags':a['tags'],'audio_a':a['audio'],'audio_b':b['audio']}
 q=json.load(open(p/'result.json'));r=dict(frame_event_counts=counts,shifted_event_frames=shifts,simultaneous_effect_frames=len(sim),simultaneous_examples=sim[:12],examples=examples,shifted_frames=len(changed),audio_changed_events=q['changed_audio_events'],pcm_different_samples=q['pcm_different_samples'])
 if q['pcm_different_samples']:
  n0=q['pcm_first'];n1=q['pcm_last'];headers=[]
  with gzip.open(p/'original/native-frames.gz','rb') as z:
   z.read(4)
   for _ in range(n):headers.append(struct.unpack('<QQQ',z.read(24)));z.read(51200)
  first=next(x for x in headers if x[2]>n0);last=next(x for x in headers if x[2]>n1)
  r['pcm_window']={'first_sample':n0,'last_sample':n1,'first_frame':first[0],'last_frame':last[0],'frame_headers':[x for x in headers if first[0]-2<=x[0]<=last[0]+1],'audio_shifts_near_window':[x for x in changed if first[0]-4<=x[0]<=last[0]+1],'all_audio_near_first':{i:{'original':f[i],'candidate':g[i]} for i in range(first[0]-2,first[0]+2)}}
 out[lane]=r;print(lane,{k:v for k,v in r.items() if k not in ('examples','simultaneous_examples','pcm_window')},flush=True)
 if 'pcm_window' in r:print('PCM window',r['pcm_window']['first_frame'],r['pcm_window']['last_frame'],r['pcm_window']['audio_shifts_near_window'],flush=True)
(D/'audio-result.json').write_text(json.dumps(out,indent=2))
