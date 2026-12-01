"""Native TIA frames -> MP4; exact frame-index and PCM sample correspondence.
No desktop capture, CFR duplication, or interpolation. Raw data retained."""
import gzip,struct,hashlib,subprocess,json,re,sys,collections,os
from pathlib import Path
import numpy as np
from PIL import Image
out=Path(sys.argv[1]);palette_source=Path(sys.argv[2])
wanted=int(sys.argv[3])
s=palette_source.read_text()
m=re.search(r'PaletteHandler::ourNTSCPalette\s*[={]+([^}]+)',s)
assert m,'standard palette not found'
vals=[int(v,16) for v in re.findall(r'0x[0-9a-fA-F]+',m.group(1))]
assert len(vals)==128,len(vals)
pal=np.zeros((256,3),np.uint8)
for i,v in enumerate(vals):pal[i*2:i*2+2]=[(v>>16)&255,(v>>8)&255,v&255]
(out/'palette.json').write_text(json.dumps(pal.tolist()))
# Telemetry index and scanline count are paired with every raw frame.
trace={}
for line in (out/'tia.log').read_text(errors='replace').splitlines():
    if line.startswith('CABIN_FRAME,'):
        _,idx,lines,ram=line.split(',');trace[int(idx)]=(int(lines),ram)
raw=out/'native-frames.gz'
pcm=out/'native-audio.s16'
# Process only complete gzip records; capture stops on a sync-flush boundary.
records=[];prev=None;start=None;end=None;last=None;natural=0;changes=0;meta_gaps=0
count=0
# Decode to a temporary RGB video stream; audio selected using native sample counters.
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','160x240','-framerate','7850/131','-i','-','-vf','scale=640:480:flags=neighbor','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-fps_mode','passthrough',str(out/'video-only.mp4')]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
with gzip.open(raw,'rb') as f:
    size=struct.unpack('<I',f.read(4))[0];assert size==160*320
    try:
        while count<wanted:
            header=f.read(24)
            if len(header)!=24:break
            idx,cyc,samples=struct.unpack('<QQQ',header)
            pixels=f.read(size)
            if len(pixels)!=size:break
            if idx not in trace:raise AssertionError(('missing trace',idx))
            if last is not None and idx!=last+1:meta_gaps+=1
            last=idx
            if idx<=10:
                prev=samples;continue
            if start is None:start=prev
            assert prev is not None
            delta=samples-prev
            prev=samples;end=samples
            h=hashlib.sha256(pixels).hexdigest()
            if records and h==records[-1][3]:natural+=1
            elif records:changes+=1
            records.append([idx,cyc,samples,h,delta,trace[idx][0]])
            im=np.frombuffer(pixels,dtype=np.uint8).reshape(320,160)[:240]
            proc.stdin.write(pal[im].tobytes())
            if count in (0,600,1800,3600,7200,14400,24000,30000):
                Image.fromarray(pal[im]).resize((640,480),Image.Resampling.NEAREST).save(out/f'native-{idx}.png')
            count+=1
    except EOFError:
        pass
proc.stdin.close();assert proc.wait()==0
assert count==wanted,(count,wanted)
assert not meta_gaps
assert all(abs(r[4]-2*r[5])<=2 for r in records),collections.Counter(r[4]-2*r[5] for r in records)
assert abs((end-start)-sum(2*r[5] for r in records))<=2
assert all(r[5]==262 for r in records)
data=pcm.read_bytes();assert end*2<=len(data),(end,len(data))
(out/'audio-trim.s16').write_bytes(data[start*2:end*2])
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(out/'video-only.mp4'),'-f','s16le','-ar','31400','-ac','1','-i',str(out/'audio-trim.s16'),'-c:v','copy','-c:a','aac','-af','highpass=f=20','-b:a','128k',str(out/'gameplay-native.mp4')],check=True)
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries','stream=codec_type,nb_read_frames,avg_frame_rate,duration','-of','json',str(out/'gameplay-native.mp4')]))
video=next(x for x in probe['streams'] if x['codec_type']=='video')
assert int(video['nb_read_frames'])==count,video
# One row per native frame: explicit monotonic source identity, timestamp, audio sample counter, raw hash.
with (out/'frame-manifest.csv').open('w') as f:
    f.write('frame,cpu_cycles,audio_samples,pixel_sha256,samples_this_frame,scanlines\n')
    for row in records:f.write(','.join(map(str,row))+'\n')
summary=dict(frames=count,first_frame=records[0][0],last_frame=records[-1][0],missing_or_duplicate_ids=meta_gaps,natural_identical_frames=natural,changed_frames=changes,sample_start=start,sample_end=end,samples=end-start,video=probe,frame_rate='7850/131',audio_rate=31400,source='Stella TIA frontbuffer and native mixed PCM; no X11 frame grabbing')
(out/'native-capture-summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
