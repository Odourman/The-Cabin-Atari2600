"""Encode actual native indexed TIA frontbuffer and mixed PCM, no simulated frames."""
from pathlib import Path
import gzip,struct,hashlib,subprocess,json,sys
import numpy as np
# Stella 6.7.1, bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94,
# src/common/PaletteHandler.cxx ourNTSCPalette (even TIA colour indices).
colors='''000000 4a4a4a 6f6f6f 8e8e8e aaaaaa c0c0c0 d6d6d6 ececec
484800 69690f 86861d a2a22a bbbb35 d2d240 e8e84a fcfc54
7c2c00 904811 a26221 b47a30 c3903d d2a44a dfb755 ecc860
901c00 a33915 b55328 c66c3a d5824a e39759 f0aa67 fcbc74
940000 a71a1a b83232 c84848 d65c5c e46f6f f08080 fc9090
840064 97197a a8308f b846a2 c659b3 d46cc3 e07cd2 ec8ce0
500084 68199a 7d30ad 9246c0 a459d0 b56ce0 c57cee d48cfc
140090 331aa3 4e32b5 6848c6 7f5cd5 956fe3 a980f0 bc90fc
000094 181aa7 2d32b8 4248c8 545cd6 656fe4 7580f0 8490fc
001c88 183b9d 2d57b0 4272c2 548ad2 65a0e1 75b5ef 84c8fc
003064 185080 2d6d98 4288b0 54a0c5 65b7d9 75cceb 84e0fc
004030 18624e 2d8169 429e82 54b899 65d1ae 75e7c2 84fcd4
004400 1a661a 328432 48a048 5cba5c 6fd26f 80e880 90fc90
143c00 355f18 527e2d 6e9c42 87b754 9ed065 b4e775 c8fc84
303800 505916 6d762b 88923e a0ab4f b7c25f ccd86e e0ec7c
482c00 694d14 866a26 a28638 bb9f47 d2b656 e8cc63 fce070'''.split();assert len(colors)==128
pal=np.repeat(np.array([list(bytes.fromhex(c)) for c in colors],dtype=np.uint8),2,axis=0)
d=Path(sys.argv[1]);out=Path(sys.argv[2]);meta=[];trace={};firstFrame=int(sys.argv[4]) if len(sys.argv)>4 else 11;lastFrame=int(sys.argv[5]) if len(sys.argv)>5 else int(sys.argv[3])
with gzip.open(d/'tia.log.gz','rt') as f:
 for l in f:
  if l.startswith('CABIN_FRAME,'):
   _,i,lines,_=l.strip().split(',');trace[int(i)]=int(lines)
video=out.with_suffix('.video.tmp.mp4');audio=out.with_suffix('.audio.tmp.s16');p=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','160x240','-framerate','7850/131','-i','-','-vf','scale=640:480:flags=neighbor','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',str(video)],stdin=subprocess.PIPE)
with gzip.open(d/'native-frames.gz','rb') as f:
 assert struct.unpack('<I',f.read(4))==(51200,)
 prev=0
 for i in range(1,int(sys.argv[3])+1):
  n,cy,s=struct.unpack('<QQQ',f.read(24));raw=f.read(51200);assert n==i and len(raw)==51200
  if i==firstFrame-1:start=s
  if i==lastFrame:stop=s
  if firstFrame<=i<=lastFrame:
   assert trace[i]==262 and s-prev==524
   p.stdin.write(pal[np.frombuffer(raw,dtype=np.uint8).reshape(320,160)[:240]].tobytes());meta.append([n,cy,s,hashlib.sha256(raw).hexdigest()])
  prev=s
 assert not f.read(1)
p.stdin.close();assert p.wait()==0
pcm=(d/'native-audio.s16').read_bytes();audio.write_bytes(pcm[2*start:2*stop]);assert audio.stat().st_size==2*524*len(meta)
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(video),'-f','s16le','-ar','31400','-ac','1','-i',str(audio),'-c:v','copy','-c:a','aac','-b:a','128k',str(out)],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_type,nb_read_frames,avg_frame_rate,duration','-of','json',str(out)]));assert int(next(x for x in probe['streams'] if x['codec_type']=='video')['nb_read_frames'])==len(meta)
(out.with_suffix('.json')).write_text(json.dumps(dict(source=str(d),frames=len(meta),first=meta[0],last=meta[-1],pcm_samples=(stop-start),pcm_sha256=hashlib.sha256(audio.read_bytes()).hexdigest(),video_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),probe=probe),indent=2));video.unlink();audio.unlink();print(probe,flush=True)
