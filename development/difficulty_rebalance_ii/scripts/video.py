from pathlib import Path
import numpy as np,subprocess,re,gzip,struct,json,wave,hashlib
D=Path('.').resolve(); out=(D/'../delivery').resolve(); emu=D/'observer'
def run(*a,**kw):return subprocess.check_output(a,**kw)
sym=run('nm','-C',str(emu)).decode()
v=int(next(re.match(r'([a-f0-9]+)',l)[1] for l in sym.splitlines() if l.endswith(' PaletteHandler::ourNTSCPalette')),16)
match=re.search(r'\.rodata\s+PROGBITS\s+([a-f0-9]+)\s+([a-f0-9]+)',run('readelf','-S',str(emu)).decode())
offset=v-int(match[1],16)+int(match[2],16)
a=np.frombuffer(emu.read_bytes()[offset:offset+1024],dtype='<u4')
assert len(a)==256 and a.max()<=0xffffff and (a[1::2]==0).all()
palette=np.column_stack(((a>>16)&255,(a>>8)&255,a&255)).astype('u1')
fps='7850/131'
runmeta=[]
def video(runname,name,start,end):
 p=D/'runs'/runname; dst=out/f'{name}.mp4';wav=D/f'{name}.wav'
 assert len((p/'loaded.bin').read_bytes())==16384 and (p/'complete.marker').exists()
 audio=(p/'native-audio.s16').read_bytes()
 ff= ['ffmpeg','-hide_banner','-loglevel','error','-y']
 segments=[]
 with gzip.open(p/'native-frames.gz') as f:
  n=struct.unpack('<I',f.read(4))[0]; assert n==160*320
  prior=0
  for i in range(1,end+1):
   ix,t,k=struct.unpack('<QQQ',f.read(24)); b=f.read(n);assert ix==i
   if i>=start:
    rgb=palette[np.frombuffer(b,dtype='u1').reshape(320,160)[15:207]]
    assert k-prior==524
    segments.append((rgb.tobytes(),audio[prior*2:k*2]))
   prior=k
 pcm=b''.join(z[1] for z in segments); assert len(pcm)==(end-start+1)*524*2
 with wave.open(str(wav),'wb') as f:
  f.setparams((1,2,31400,0,'NONE','not compressed'));f.writeframes(pcm)
 pcm_np=np.frombuffer(pcm,'<i2')
 assert np.ptp(pcm_np.astype('i4'))>0,(name,np.unique(pcm_np))
 subprocess.run(ff+['-f','rawvideo','-pix_fmt','rgb24','-s','160x192','-r',fps,'-i','-','-i',str(wav),'-vf','scale=640:480:flags=neighbor,setsar=1','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart','-shortest',str(dst)],input=b''.join(z[0] for z in segments),check=True)
 wav.unlink()
 q=json.loads(run('ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,width,height,sample_rate,nb_frames','-of','json',str(dst)))
 assert {x['codec_type'] for x in q['streams']}=={'audio','video'} and q['streams'][0]['nb_frames']==str(end-start+1),q
 runmeta.append(dict(path=dst.name,sha=hashlib.sha256(dst.read_bytes()).hexdigest(),size=dst.stat().st_size,origin=runname,frames=[start,end],sound_range=[int(pcm_np.min()),int(pcm_np.max())],observer_sha=hashlib.sha256(emu.read_bytes()).hexdigest(),palette_file_offset=hex(offset),visible_crop=[0,15,160,192],candidate_sha=hashlib.sha256((p/'loaded.bin').read_bytes()).hexdigest(),streams=q['streams']))

rows=json.loads((D/'runs/REBAL_ui_X11/rows.json').read_text())
rr=[(i,bytes.fromhex(hexram)) for i,_,hexram in rows]
for mode,label in [(0,'CLASSIC'),(64,'EXPERT')]:
 first=next(i for i,b in rr if b[0x74]==mode and b[0x40]==1 and b[0x41]==0)
 death=next(i for i,b in rr if i>first+30 and b[0x74]==mode and b[0x41] not in (0,255))
 start=first+4
 end=min(start+479,death+52)
 assert end-start>120,(mode,start,end)
 video('REBAL_ui_X11','CABIN_REBALANCE_II_'+label,start,end)
(out/'CABIN_REBALANCE_II_VIDEO_INDEX.json').write_text(json.dumps(runmeta,indent=2))
print(runmeta)
