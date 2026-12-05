"""Archive-local G6 TIA mask/raster/audio audit. One-shot injected and natural separate.
No code or emulator mutation. Short recordings missing encoded derivative are encoded
from original indexed raw frames and original PCM with pinned Stella palette from native archive.
"""
from pathlib import Path
import zipfile,gzip,hashlib,struct,io,collections,csv,json,re,subprocess,sys
import numpy as np
ROOT=Path(__file__).parent
ROM='e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796'
def sha(b):return hashlib.sha256(b).hexdigest()
def manifest(z):
 assert z.testzip() is None
 n=0
 for line in z.read('SHA256SUMS.txt').decode().splitlines():
  h,p=line.split(maxsplit=1);assert sha(z.read(p.removeprefix('./').removeprefix('*')))==h,p;n+=1
 return n
def analyse(path,prefix,z,pal):
 S={k:int(v,16)-128 for k,v in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',z.read(prefix+'bank3.sym').decode(),re.M)}
 B={k:int(v,16)-0xf000 for k,v in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',z.read(prefix+'bank0.sym').decode(),re.M)}
 rom=z.read(prefix+'TheCabin_NTSC_F6.bin');assert sha(rom)==ROM
 def v(r,k,i=0):return r[S[k]+i]
 V={};T={};P={};visible=None;poll=[];injections=[];A={};audio=[];complete=None
 for l in gzip.decompress(z.read(prefix+'tia.log.gz')).decode().splitlines():
  if l.startswith('GR_VISIBLE,'):visible=bytes.fromhex(l.split(',')[1])
  elif l.startswith('HEALTH_TIMINT,'):poll.append(tuple(map(int,l.split(',')[1:])))
  elif l.startswith('CABIN_AUDIO,'):
   _,reg,val,cy=l.split(',');audio.append((reg,int(val),int(cy)))
  elif l.startswith('CABIN_FIXTURE,'):injections.append(int(l.split(',')[1]))
  elif l=='CABIN_INPUT_COMPLETE':complete=max(T)
  elif l.startswith('CABIN_FRAME,'):
   _,n,sc,r=l.split(',');n=int(n);T[n]=bytes.fromhex(r);V[n]=visible;P[n]=(int(sc),poll);A[n]=audio;visible=None;poll=[];audio=[]
 assert complete is not None
 c=collections.Counter();bad=[];worst={};gaps=[0,0];maxgap=[0,0];gapw={};corp_gap=[0,0];lastshow=[None,None];rawm=[];selected=[];frames=[];last=None;sample0=None;sample_end=None;actual_gaps=[];heat=np.zeros((12,13),int)
 for n,(sc,ps) in P.items():
  if n<=3:continue
  c['telemetry']+=1
  if sc!=262 or len(ps)!=2:bad.append([n,'raster_poll',sc,ps]);continue
  for name,p,lim in [('vb',ps[0],2600),('os',ps[1],2150)]:
   if p[1]>c['max_'+name]:c['max_'+name]=p[1];worst[name]=dict(frame=n,poll=p,after=T[n].hex(),before=T[n-1].hex(),visible=V[n].hex() if V[n] else None)
   if p[1]>lim or p[3]&128:bad.append([n,'timer',name,p])
  c['over2050']+=ps[1][1]>2050
 has_manifest=prefix+'frame-manifest.csv' in z.namelist();old={int(r['frame']):r for r in csv.DictReader(io.StringIO(z.read(prefix+'frame-manifest.csv').decode()))} if has_manifest else {};ids=set(old) if old else set(range(11,131))
 def choose(r):
  if v(r,'Dead')>=72:return 'result',None
  md=v(r,'MonDir');sw=v(r,'Swing')
  if sw and md&1:return 'axe',None
  i=(md>>1 if sw else md)&1
  for j in (i,i^1):
   if v(r,'HP',j):return 'monster',j
   if not sw and v(r,'Stun',j):return 'corpse',j
  return ('axe' if sw else 'empty'),None
 def p1(exp,typ,x,y,flip,mask,scale):
  b=rom[B['Sprite'+str(typ)]:B['Sprite'+str(typ)]+(16 if scale==2 else 12)]
  for line in range(1,100):
   sr=(39 if line in (41,42) else (line-1)//2*2+1)-y
   if not 0<=sr<len(b):continue
   q=b[sr]&mask
   for j in range(8):
    if q&(1<<(j if flip else 7-j)):
     px=x+31+(scale-1)+j*scale
     for k in range(scale):
      if 0<=px+k<160:exp[78+line,px+k]=True
 DX=[8,-8,0,0,6,6,-6,-6];DY=[2,2,12,-8,10,-6,10,-6]
 with gzip.GzipFile(fileobj=io.BytesIO(z.read(prefix+'native-frames.gz'))) as f,gzip.GzipFile(fileobj=io.BytesIO(z.read(prefix+'p1-mask.gz'))) as g:
  assert struct.unpack('<I',f.read(4))[0]==51200
  for n in range(1,complete+1):
   i,cy,sample=struct.unpack('<QQQ',f.read(24));raw=f.read(51200);j=struct.unpack('<Q',g.read(8))[0];mask=np.frombuffer(g.read(51200),dtype=np.uint8).reshape(320,160);assert i==j==n and len(raw)==51200 and np.all(mask<=1)
   if n not in ids:last=sample;continue
   if sample0 is None:sample0=last
   assert sample-last==2*P[n][0];row=[n,cy,sample,sha(raw),sample-last,P[n][0]];rawm.append(row);last=sample;sample_end=sample
   if old:
    r=old[n];assert r['pixel_sha256']==row[3] and int(r['cpu_cycles'])==cy and int(r['audio_samples'])==sample
   if not has_manifest:frames.append(pal[np.frombuffer(raw,np.uint8).reshape(320,160)[:240]].tobytes())
   r=V[n];assert r is not None;act,j=choose(r);c[act]+=1;c['selected']+=1
   exp=np.zeros((320,160),bool);got=mask.astype(bool);a=np.frombuffer(raw,np.uint8).reshape(320,160)
   if act=='monster':p1(exp,[5,6,12,6][(v(r,'Tick')>>3)&3],v(r,'MonsterX',j),v(r,'MonsterY',j),v(r,'ChaseDir',j)==1,255,2)
   elif act=='corpse':p1(exp,5,v(r,'MonsterX',j),v(r,'MonsterY',j),False,60 if v(r,'Stun',j)>=9 else 24,2)
   elif act=='axe':
    aim=v(r,'SwingAim');x=v(r,'GirlX')+DX[aim];yy=v(r,'GirlY')+DY[aim]
    if -7<=x<=103 and -7<=yy<=99:
     y=yy if aim<4 else yy&~1 if aim&1 else yy|1;w=min(104,x+8)-max(0,x);fl=aim in (1,6,7)
     m=sum(1<<(k if fl else 7-k) for k in range(8) if (k>=8-w if x<0 else k<w) and 28<=31+x+k<=131);p1(exp,[8,8,9,10,7,7,7,7][aim],x,y,fl,m,1)
   diff=int((got!=exp).sum());outside=int(got[:78].sum()+got[178:].sum()+got[78:178,:28].sum()+got[78:178,132:].sum());c['p1_bad_pixels']+=diff;c['outside_p1']+=outside
   if diff or outside:bad.append([n,'p1',act,diff,outside,np.argwhere(got!=exp)[:10].tolist()])
   if act!='result':
    x,y=v(r,'GirlX'),v(r,'GirlY');dead=v(r,'Dead');pose=(3 if dead<12 else 4) if dead else (1+bool(v(r,'Tick')&8) if v(r,'Walk') else 0);fl=bool(v(r,'Facing')&8);want=np.zeros((100,160),bool)
    for row,b in enumerate(rom[B['Sprite'+str(pose)]:B['Sprite'+str(pose)]+12]):
     for k in range(8):
      if b&(1<<(k if fl else 7-k)):want[y+row,x+31+k]=1
    diff=int((want!=(a[78:178,:]==30)).sum());c['p0_bad_pixels']+=diff;c['p0_frames']+=1
    if diff:bad.append([n,'p0',diff])
   if act=='monster' and not got.any():bad.append([n,'missing_scheduled']);c['missing_scheduled']+=1
   if not v(r,'Dead'):
    c['live_frames']+=1;heat[v(r,'GirlY')//8,v(r,'GirlX')//8]+=1
   if act=='corpse' and any(v(r,'HP',k) for k in (0,1)):c['corpse_with_live']+=1
   for k in (0,1):
    if not v(r,'Dead') and v(r,'HP',k):
     c['live_slot_frames']+=1
     if act=='monster' and j==k and got.any():gaps[k]=0;corp_gap[k]=0;lastshow[k]=n;c['live_slot_displayed']+=1
     else:
      gaps[k]+=1;corp_gap[k]+=act=='corpse';c['live_hidden_'+act]+=1
      if gaps[k]>maxgap[k]:maxgap[k]=gaps[k];gapw[k]=dict(frame=n,gap=gaps[k],corpse_passes=corp_gap[k],last_show=lastshow[k],ram=r.hex())
    else:gaps[k]=corp_gap[k]=0;lastshow[k]=None
  assert not f.read(1) and not g.read(1)
 assert len(rawm)==len(ids)
 pcm=z.read(prefix+'native-audio.s16')[sample0*2:sample_end*2];assert len(pcm)==len(ids)*524*2
 if has_manifest:assert pcm==z.read(prefix+'audio-trim.s16')
 a=np.frombuffer(pcm,'<i2');c['pcm_samples']=len(a);c['pcm_clipped']=int(np.sum((a==-32768)|(a==32767)));c['pcm_peak']=int(np.max(np.abs(a.astype(np.int32))))
 d=ROOT/'derived'/path.stem/prefix.strip('/');d.mkdir(parents=True,exist_ok=True)
 if not has_manifest:
  (d/'audio-trim.s16').write_bytes(pcm)
  with (d/'frame-manifest.csv').open('w',newline='') as f:w=csv.writer(f);w.writerow(['frame','cpu_cycles','audio_samples','pixel_sha256','samples_this_frame','scanlines']);w.writerows(rawm)
  subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','160x240','-framerate','7850/131','-i','-','-f','s16le','-ar','31400','-ac','1','-i',str(d/'audio-trim.s16'),'-vf','scale=640:480:flags=neighbor','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-af','highpass=f=20','-b:a','128k',str(d/'gameplay-native.mp4')],input=b''.join(frames),check=True)
  probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(d/'gameplay-native.mp4')]));(d/'ffprobe.json').write_text(json.dumps(probe,indent=2));assert int(next(x for x in probe['streams'] if x['codec_type']=='video')['nb_read_frames'])==len(ids)
 else:
  probe=json.loads(z.read(prefix+'ffprobe.json'));assert int(next(x for x in probe['streams'] if x['codec_type']=='video')['nb_read_frames'])==len(ids)
 # Capture timing at injected first two full frames, no inference from model.
 fixtures=[dict(frame=n,polls=P[n][1],after=T[n].hex(),visible=V[n].hex()) for n in range(injections[0],injections[0]+2)] if injections else []
 return dict(file=path.name,prefix=prefix,counts=dict(c),bad=bad,maxgap=maxgap,gapw=gapw,worst=worst,injections=injections,fixture_timing=fixtures,heat=heat.tolist(),selected_sha=sha(''.join(r[3] for r in rawm).encode()),pcm_sha=sha(pcm),duration=float(probe['format']['duration']))
if __name__=='__main__':
 pal=np.array(json.loads(zipfile.ZipFile('/mnt/data/G6_CLOSURE_NATIVE_A_0.zip').read('natural/palette.json')),np.uint8);out=[]
 for arg in sys.argv[1:]:
  p=Path(arg);z=zipfile.ZipFile(p);n=manifest(z)
  for prefix in sorted(x[:-len('native-frames.gz')] for x in z.namelist() if x.endswith('native-frames.gz')):
   x=analyse(p,prefix,z,pal);x['manifest_entries']=n;out.append(x);print(p.name,prefix,x['counts'],'gaps',x['maxgap'],'bad',x['bad'][:3], 'fixture timing',[(r['frame'],[(q[1],q[3]) for q in r['polls']]) for r in x['fixture_timing']],flush=True)
 (ROOT/'raw-results.json').write_text(json.dumps(out,indent=2))
