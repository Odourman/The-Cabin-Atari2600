#!/usr/bin/env python3
"""Read-only native capture audit, after Stella exits. Actual RIOT poll ages,
exact raw frame manifests and paired protected state and audio events."""
from pathlib import Path
import sys,json,csv,hashlib,gzip,struct,collections
mode=sys.argv[1];D=Path(sys.argv[2])
def telemetry(d):
 t={};polls={};audio={};pending=[];sounds=[]
 for l in (d/'tia.log').read_text().splitlines():
  if l.startswith('HEALTH_TIMINT,'):pending.append(tuple(map(int,l.split(',')[1:])))
  elif l.startswith('CABIN_AUDIO,'):
   _,reg,val,cy=l.split(',');sounds.append((reg,int(val)))
  elif l.startswith('CABIN_FRAME,'):
   _,n,sc,h=l.split(',');n=int(n);t[n]=(int(sc),bytes.fromhex(h));polls[n]=pending;audio[n]=sounds;pending=[];sounds=[]
 return t,polls,audio
if mode=='witness':
 r=json.loads((D/'health-timing.json').read_text());c=collections.Counter();ages={}
 for q in r['reports']:
  assert len(q['first_timer_polls'])==2,q
  vb,os=q['first_timer_polls'];c['frames']+=1
  c['bad_raster']+=q['scanlines']!=262
  c['over_vb']+=vb[1]>2600;c['over_os']+=os[1]>2150;c['timeout_first_poll']+=bool((vb[3]|os[3])&0x80)
  ages.setdefault(q['witness'],set()).add((vb[1],os[1],q['scanlines'],os[3]))
 result={'counts':dict(c),'by_witness':{k:sorted(v) for k,v in ages.items()},'non262':r['all_non262']}
 print('NATIVE_WITNESS',json.dumps(result),flush=True);(D/'v3-witness-audit-corrected.json').write_text(json.dumps(result,indent=2))
 assert c['frames']==96 and not any(c[k] for k in ('bad_raster','over_vb','over_os','timeout_first_poll'))
 assert all(n<=3 for n,sc in r['all_non262'])
elif mode=='natural':
 B=Path(sys.argv[3]);T,P,A=telemetry(D);TB,PB,AB=telemetry(B);counts=collections.Counter()
 # Compare all persistent variables, excluding scratch/render aliases and stack.
 keep=list(range(0x80,0x9b))+[0x99,0xa0,0xa1]+list(range(0xc0,0xe0))+[0xee,0xef]+list(range(0xf0,0xf5))
 M={int(r['frame']):r for r in csv.DictReader((D/'frame-manifest.csv').open())}
 MB={int(r['frame']):r for r in csv.DictReader((B/'frame-manifest.csv').open())}
 assert set(M)==set(MB) and len(M)==18000
 maxos=maxvb=0;bad=[];diff=[]
 with gzip.open(D/'native-frames.gz','rb') as f:
  sz=struct.unpack('<I',f.read(4))[0];assert sz==51200
  for n in range(1,max(M)+1):
   idx,cy,sample=struct.unpack('<QQQ',f.read(24));raw=f.read(sz);assert idx==n and len(raw)==sz
   if n not in M:continue
   h=hashlib.sha256(raw).hexdigest();assert h==M[n]['pixel_sha256'] and int(M[n]['cpu_cycles'])==cy and int(M[n]['audio_samples'])==sample
   counts['raw_sha_checked']+=1
   counts['pixel_diff']+=h!=MB[n]['pixel_sha256']
   counts['state_diff']+=any(T[n][1][a-128]!=TB[n][1][a-128] for a in keep)
   counts['audio_event_diff']+=A[n]!=AB[n]
   if counts['state_diff'] and len(diff)<10 and any(T[n][1][a-128]!=TB[n][1][a-128] for a in keep):diff.append([n,[(hex(a),TB[n][1][a-128],T[n][1][a-128]) for a in keep if TB[n][1][a-128]!=T[n][1][a-128]]])
 for n,(sc,raw) in T.items():
  if n<=3:continue
  counts['measured_frames']+=1;counts['raster_bad']+=sc!=262
  p=P[n]
  if len(p)!=2:counts['poll_pair_bad']+=1;bad.append([n,'pair',p[:10]]);continue
  vb,os=p;maxvb=max(maxvb,vb[1]);maxos=max(maxos,os[1])
  counts['pa7_edge_flag_frames']+=bool((vb[3]|os[3])&0x40)
  fail=vb[1]>2600 or os[1]>2150 or bool((vb[3]|os[3])&0x80)
  counts['poll_budget_bad']+=fail
  if fail and len(bad)<30:bad.append([n,'budget',p])
 a=(D/'native-audio.s16').read_bytes();b=(B/'native-audio.s16').read_bytes()
 # Event and PCM are distinct; optimized event timing can legitimately alter PCM.
 audio_common=min(len(a),len(b));pcm_diff=sum(x!=y for x,y in zip(a[:audio_common],b[:audio_common]))
 result={'counts':dict(counts),'max_vblank':maxvb,'max_overscan':maxos,'pcm_common_bytes':audio_common,'pcm_byte_diff':pcm_diff,'state_examples':diff,'poll_failures':bad[:30],'startup':[(n,sc) for n,(sc,raw) in T.items() if n<=3]}
 (D/'v3-native-compare-corrected.json').write_text(json.dumps(result,indent=2));print('NATIVE_NATURAL_CORRECTED',json.dumps(result),flush=True)
 assert not any(counts[k] for k in ('pixel_diff','state_diff','audio_event_diff','raster_bad','poll_pair_bad','poll_budget_bad'))
else:raise ValueError(mode)
