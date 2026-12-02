"""Capture matched natural controller replays from a Stella libretro core."""
from collections import Counter
import ctypes as C
import json
from pathlib import Path
import re
import sys
import hashlib

import numpy as np
from PIL import Image

core_path, root, output = (Path(arg).resolve() for arg in sys.argv[1:4])
key = sys.argv[5]
count = int(sys.argv[4])
output.mkdir(parents=True, exist_ok=True)
core = C.CDLL(str(core_path))
Env = C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p)
Video = C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
Poll = C.CFUNCTYPE(None)
Input = C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
Audio = C.CFUNCTYPE(None,C.c_int16,C.c_int16)
Batch = C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t)
class Var(C.Structure):
    _fields_=[('key',C.c_char_p),('value',C.c_char_p)]
class Game(C.Structure):
    _fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
class LibInfo(C.Structure):
    _fields_=[('name',C.c_char_p),('version',C.c_char_p),('extensions',C.c_char_p),
              ('need_path',C.c_bool),('block_extract',C.c_bool)]
opts={b'stella_console':b'ntsc',b'stella_phosphor':b'off',b'stella_palette':b'standard',
      b'stella_filter':b'disabled',b'stella_stereo':b'off'}
@Env
def env(cmd, ptr):
    if cmd==10:
        return C.cast(ptr,C.POINTER(C.c_int))[0]==1
    if cmd==15:
        var=C.cast(ptr,C.POINTER(Var)).contents
        if var.key in opts:
            var.value=opts[var.key]
            return True
    if cmd==17:
        C.cast(ptr,C.POINTER(C.c_bool))[0]=False
        return True
    return cmd in (8,11,16,32,35,37)
image=None
buttons=()
samples=bytearray()
@Video
def video(ptr,w,h,pitch):
    global image
    if ptr:
        image=np.frombuffer(C.string_at(ptr,h*pitch),np.uint8).reshape(h,pitch)[:,:4*w].copy().reshape(h,w,4)[:,:,[2,1,0]]
@Input
def joy(port,device,index,key):
    return int(port==0 and key in buttons)
@Audio
def audio(a,b):
    pass
@Batch
def batch(ptr,n):
    samples.extend(C.string_at(ptr,n*4))
    return n
@Poll
def poll():
    pass
for label, cb in [('environment',env),('video_refresh',video),('audio_sample',audio),
                  ('audio_sample_batch',batch),('input_poll',poll),('input_state',joy)]:
    getattr(core,'retro_set_'+label)(cb)
core.retro_get_memory_data.restype=C.c_void_p
core.retro_get_memory_size.restype=C.c_size_t
core.retro_load_game.restype=C.c_bool
core.retro_init()
info=LibInfo()
core.retro_get_system_info(C.byref(info))
print(info.name.decode(), info.version.decode(), flush=True)
symbols=(root/'A2/fullgame/build/bank3.sym').read_text()
s={m[1]:int(m[2],16)-128 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',symbols,re.M)}
def get(r,k,i=0):
    return r[s[k]+i]
def policy(n,r):
    dead=get(r,'Dead')
    stress='stress' in output.name
    if dead:
        # Keep the original media route and exercise the real reset switch in the stress route.
        return ((3,) if stress else (8,)) if dead>=72 and n%24>=12 else ()
    x,y=get(r,'GirlX'),get(r,'GirlY')
    monsters=[(get(r,'MonsterX',i),get(r,'MonsterY',i)) for i in range(2) if get(r,'HP',i)]
    if not monsters:
        target=(47,44)
    else:
        mx,my=min(monsters,key=lambda p:abs(p[0]-x)+abs(p[1]-y))
        # Change sides by looping well above or below the pursuer.
        targets=[(19,24),(76,24),(76,67),(19,67)]
        if 'right-path' in output.name:
            targets=[(19,67),(78,69),(90,55),(90,44)]
        target=targets[(n//145)%4]
        if abs(mx-x)<13 and abs(my-y)<16:
            target=(max(5,min(91,x+(22 if x>=mx else -22))),max(5,min(78,y+(22 if y>=my else -22))))
    if stress:
        sequence=((6,), (7,), (5,), (4,), (6,4), (7,5), (), (7,4), (6,5))
        move=sequence[(n//31+n//311)%len(sequence)]
        return move + ((0,) if n%23<5 else ())
    xx,yy=target
    return tuple([7 if x<xx else 6] * (abs(x-xx)>2) + [5 if y<yy else 4] * (abs(y-yy)>2))

before_frames=output/'A2.rgb'
baseline=[]
if key!='A2':
    input_record=json.loads((output/'inputs.json').read_text())
    ram_record=(output/'A2.riot').read_bytes()
    baseline=[(b,ram_record[i*128:(i+1)*128]) for i,b in enumerate(input_record)]
    audio_baseline=json.loads((output/'A2/natural.json').read_text())['pcm_sha256']
out=output/key
out.mkdir(exist_ok=True)
file=root/key/'TheCabin_NTSC_F6.bin'
buf=C.create_string_buffer(file.read_bytes())
assert core.retro_load_game(C.byref(Game(str(file).encode(),C.addressof(buf),16384,None)))
core.retro_reset()
assert core.retro_get_memory_size(2)==128
ram_ptr=core.retro_get_memory_data(2)
recent=[]
best={}
samples.clear()
rows=[]
diff_frames=0
worst_span=0
coverage=Counter()
with before_frames.open('wb' if key=='A2' else 'rb') as raw:
    for i in range(count):
        prior=C.string_at(ram_ptr,128)
        buttons=policy(i,prior) if key=='A2' else baseline[i][0]
        core.retro_run()
        if i<12:
            samples.clear()
        ram=C.string_at(ram_ptr,128)
        assert image is not None
        if key=='A2':
            baseline.append((buttons,ram))
            raw.write(image.tobytes())
        else:
            assert i<12 or ram==baseline[i][1],(key,i,'RIOT differs')
            base=np.frombuffer(raw.read(image.size),np.uint8).reshape(image.shape)
            yy,xx=np.where(np.any(base!=image,axis=2))
            if len(xx) and i>=12:
                assert len(xx)<=160 and max(xx)-min(xx)<16 and max(yy)-min(yy)<20,(key,i,xx.tolist(),yy.tolist())
                diff_frames+=1
                worst_span=max(worst_span,int(max(yy)-min(yy)+1))
        hp=[get(prior,'HP',j) for j in range(2)]
        if i>=12:
            coverage['live']+=not get(prior,'Dead')
            coverage['result']+=get(prior,'Dead')>=72
            coverage['two_monsters']+=all(hp)
            coverage['axe_swing']+=bool(get(prior,'Swing'))
            coverage['reset_transitions']+=bool(get(prior,'Dead') and not get(ram,'Dead'))
            doors=''.join(str(bool(get(prior,'DoorOpen',j))*1) for j in range(2))
            coverage['doors_'+doors]+=1
        md=(get(prior,'MonDir')+1)&255
        state=None
        if get(prior,'Dead')==0 and not get(prior,'Swing') and sum(h>0 for h in hp)==1:
            slot=md&1
            if not hp[slot]:
                slot^=1
            if hp[slot]:
                x,y=[get(prior,k,slot) for k in ('MonsterX','MonsterY')]
                flip=get(prior,'ChaseDir',slot)==1
                pose=(get(prior,'Tick')>>3)&1
                state=(x,y,flip,pose,slot)
        rows.append(state)
        if state is None or not 15<=state[0]<=73 or not 13<=state[1]<=70:
            recent=[]
            continue
        if recent and recent[-1][1][2:3]!=state[2:3]:
            recent=[]
        recent.append((i,state,image.copy()))
        recent=recent[-48:]
        if len(recent)>=32 and len({r[1][3] for r in recent})==2:
            delta=recent[-1][1][0]-recent[0][1][0]
            direction='L' if state[2] else 'R'
            if (delta<0 if direction=='L' else delta>0) and (direction not in best or abs(delta)>best[direction][0]):
                best[direction]=(abs(delta),list(recent))
audio_hash=hashlib.sha256(samples).hexdigest()
if key=='A2':
    audio_baseline=audio_hash
    (output/'inputs.json').write_text(json.dumps([b for b,_ in baseline]))
    (output/'A2.riot').write_bytes(b''.join(r for _,r in baseline))
assert audio_hash==audio_baseline,(key,'PCM difference')
clips={}
for direction,(_,seq) in best.items():
    clips[direction]=[seq[0][0],seq[-1][0]]
    imgs=[Image.fromarray(row[2]) for row in seq]
    imgs[0].save(out/f'native-{direction}.gif',save_all=True,append_images=imgs[1:],
                 duration=([20,10,20]*16)[:len(imgs)],loop=0,disposal=2,optimize=False)
    for pose in range(2):
        snapshot=next(t for t in seq if t[1][3]==pose)
        Image.fromarray(snapshot[2]).save(out/f'{direction}-{pose}.png')
    np.savez_compressed(out/f'{direction}.npz',frames=np.array([row[2] for row in seq]),states=np.array([r[1] for r in seq]))
print(key,'clips',clips,'changed frames',diff_frames,flush=True)
report=dict(frames=count,framestate='RIOT 128 bytes matched A2 after 12 startup frames',video_geometry=list(image.shape[:2][::-1]),
                  rgb_changed_frames=diff_frames,max_changed_height=worst_span,pcm_sha256=audio_hash,clips=clips,coverage=dict(coverage))
(out/'state.json').write_text(json.dumps(rows))
(out/'natural.json').write_text(json.dumps(report,indent=2)+'\n')
