from pathlib import Path
import collections as C,gzip,struct,hashlib,json
N=Path(__file__).resolve().parent; W=N.parent; CORE=W/'inputs/core'
def arm(name,ui=False):
 p=N/'runs'/name; st={};au=[];po=[];bl=[];stack=0;guards=C.Counter();readbacks=[]; f=None
 src=p/'tia.log.gz' if ui else N/'scans3'/(name+'.csv')
 with (gzip.open(src,'rt') if src.suffix=='.gz' else src.open()) as f:
  for line in f:
   a=line.strip().split(',')
   if a[0]=='CABIN_FRAME':
    st[int(a[1])]=dict(lines=int(a[2]),ram=bytes.fromhex(a[3]),audio=au,poll=po,blank=bl);au=[];po=[];bl=[]
   elif a[0]=='CABIN_AUDIO':au.append((a[1],int(a[2]),int(a[3])))
   elif a[0]=='HEALTH_TIMINT':po.append(tuple(map(int,a[1:])))
   elif a[0]=='CABIN_BLANK':bl.append(tuple(map(int,a[1:])))
   elif a[0]=='SAFE_STACK': stack=max(stack,255-int(a[2]))
   elif a[0]=='H5_FIXTURE_READBACK':readbacks.append(a[2])
   elif a[0].startswith(('SAFE_','BUSERROR','FRAMEERROR')):guards[a[0]]+=1
 audio=(p/'native-audio.s16').read_bytes()
 pictures=gzip.open(p/'native-frames.gz')
 n=struct.unpack('<I',pictures.read(4))[0];lo=0
 while hdr:=pictures.read(24):
  i,t,hi=struct.unpack('<QQQ',hdr); data=pictures.read(n)
  assert len(data)==n
  if i in st: st[i].update(rgb=hashlib.sha256(data).hexdigest(),pcm=hashlib.sha256(audio[lo*2:hi*2]).hexdigest(),rawlen=hi-lo,t=t)
  lo=hi
 pictures.close()
 return st,stack,guards,readbacks
def gates(seq):
 vb=os=0;mature=0;fail=[]
 for i,fr in seq.items():
  if i<=1:continue
  if any(k not in fr for k in ('pcm','rgb','t')):fail.append([i,'missing capture']);continue
  a=fr['blank'];starts=[c for reg,c,*_ in a if not reg&2]; end=[c for reg,c,*_ in a if reg&2 and starts and c>starts[0]]
  p=fr['poll']
  if not (fr['lines']==262 and len(starts)==1 and end and end[0]-starts[0]==192*76 and len(p)==2 and not(p[0][3]|p[1][3])):
   fail.append([i,'raster',fr['lines'],starts,end,p]);continue
  mature+=1;vb=max(vb,p[0][1]);os=max(os,p[1][1])
  if p[0][1]>2600 or p[1][1]>2150:fail.append([i,'budget',p])
 return dict(vb=vb,os=os,mature=mature,fail=fail)
jobs=json.loads((CORE/'evidence/input-map.json').read_text())
d=[];WIT={}
for j in jobs:
 name=j['name']
 a,ast,ag,ar=arm('base_'+name);b,bst,bg,br=arm('new_'+name)
 tally=C.Counter();diffs=[];ram=C.Counter();witness={}; timing=gates(b)
 for i in sorted(b.keys()&a.keys()):
  if i<=10:continue
  x=a[i];y=b[i];p=x['ram'];q=y['ram']
  if p[64]!=1 or q[64]!=1 or p[65]>=72 or q[65]>=72:continue
  keys={idx+128 for idx,(u,v) in enumerate(zip(p[:117],q[:117])) if u!=v}
  ram.update(hex(k) for k in keys)
  match=not(keys-{0xcb,0xcc})
  if match:tally['matched']+=1
  if not keys:tally['exact_RAM']+=1
  for k in ('lines','rgb','pcm','poll'):
   if x[k]!=y[k]:
    tally['total_'+k]+=1
    if match:tally['matched_diff_'+k]+=1
  if x['audio']!=y['audio']:
   tally['total_audio_event_diff']+=1
   if match:tally['matched_diff_audio_events']+=1
  if match and x['audio']==y['audio']:tally['matched_equal_events']+=len(x['audio'])
  if match and x['pcm']==y['pcm']:tally['matched_equal_pcm_samples']+=x['rawlen']
  if x['audio']!=y['audio'] or x['pcm']!=y['pcm'] or x['rgb']!=y['rgb']:
   diffs.append(dict(frame=i,keys=sorted(hex(k) for k in keys),match=match,register_old=x['audio'],register_new=y['audio'],rgb_equal=x['rgb']==y['rgb'],pcm_equal=x['pcm']==y['pcm']))
  witness[i]=[l[1] for l in y['poll']]
 d.append(dict(name=name,tally=dict(tally),ram=dict(ram),nonmatches=diffs,stack=[ast,bst],gates=timing,fixture_readbacks_equal=ar==br,fixture_records=len(br),guards=dict(bg)))
 WIT[name.removeprefix('IC_')]=witness
w=[]
for name,frame,vb,os in json.loads((CORE/'evidence/IC-p2m.signoff.json').read_text())['witnesses']:
 result=WIT[name][frame];w.append([name,frame,[vb,os],result,[vb,os]==result])
counts=C.Counter()
for r in d: counts.update(r['tally'])
out=dict(sets=len(d),counts=dict(counts),max_vb=max(v['gates']['vb'] for v in d),max_os=max(v['gates']['os'] for v in d),max_stack=max(v['stack'][1] for v in d),mature=sum(v['gates']['mature'] for v in d),witnesses=w,sets_with_budget_errors=[v['name'] for v in d if v['gates']['fail']],records=d)
u=N/'runs/REBAL_ui_X11'
if (u/'checks.json').exists():
 t,s,g,rb=arm('REBAL_ui_X11',True);out['UI']=dict(gates=gates(t),stack=s,checks=json.loads((u/'checks.json').read_text()),guards=dict(g))
(W/'evidence/native-audit.json').write_text(json.dumps(out,indent=2))
print({k:v if k!='UI' else {u:i for u,i in v.items() if u!='checks'} for k,v in out.items() if k!='records'})
for v in d:
 if v['nonmatches'] or v['gates']['fail']:print(v['name'],v['tally'],v['nonmatches'][:2],v['gates']['fail'][:2])
