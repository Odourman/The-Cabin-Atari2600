"""Export selected original indexed frames and matching native PCM; never synthesize gameplay."""
import sys,json,re,gzip,struct,hashlib,subprocess
from pathlib import Path
e=Path(sys.argv[1]);r=json.loads((e/'stress-audit.json').read_text());want=set()
for i in r['witnesses'].values():want.update(j for j in (i-1,i,i+1) if 1<j<=r['counts']['actual_frames'])
s=(Path(__file__).parent/'video_native.py').read_text();colors=re.search("colors='''(.*?)'''",s,re.S).group(1).split();assert len(colors)==128
palette=[bytes.fromhex(c) for c in colors for _ in (0,1)];out=e/'snapshots';out.mkdir(exist_ok=True);rows=[]
with gzip.open(e/'c1/native-frames.gz','rb') as f,open(e/'c1/native-audio.s16','rb') as audio:
 assert struct.unpack('<I',f.read(4))==(51200,)
 prev=0
 for i in range(1,r['counts']['actual_frames']+1):
  idx,cy,sample=struct.unpack('<QQQ',f.read(24));raw=f.read(51200);assert idx==i and len(raw)==51200
  if idx in want:
   stem=out/f'frame-{idx:06d}';stem.with_suffix('.indexed.bin').write_bytes(raw)
   rgb=b''.join(palette[x] for x in raw[:160*240]);subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','160x240','-i','pipe:0','-vf','scale=640:480:flags=neighbor','-frames:v','1','-update','1',str(stem.with_suffix('.png'))],input=rgb,check=True)
   audio.seek(2*prev);pcm=audio.read(2*(sample-prev));stem.with_suffix('.s16').write_bytes(pcm)
   rows.append({'frame':idx,'cumulative_CPU_cycles':cy,'sample_start':prev,'sample_end':sample,'indexed_sha256':hashlib.sha256(raw).hexdigest(),'PCM_sha256':hashlib.sha256(pcm).hexdigest()})
  prev=sample
(out/'SNAPSHOT_PROVENANCE.json').write_text(json.dumps({'palette':'Stella 6.7.1 standard NTSC palette; original indexed 160x320 bytes preserved, PNG display crop 160x240 scaled 640x480 nearest-neighbour','frames':rows},indent=2));print('ORIGINAL_NATIVE_SNAPSHOTS',len(rows))
