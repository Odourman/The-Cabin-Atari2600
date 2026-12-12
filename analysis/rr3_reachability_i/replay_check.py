"""Read raw logs and compare complete unchanged prefixes and selected native targets."""
import sys,json,gzip,struct,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;V=D.parent/'ver';sys.path.insert(0,str(D.parent/'audit'));import model as m

def frames(p):
 out={};poll=[];fixture=0
 for l in gzip.open(p/'tia.log.gz','rb'):
  if l.startswith(b'HEALTH_TIMINT,'):poll.append(tuple(map(int,l.split(b',')[1:5])))
  elif l.startswith(b'H5_FIXTURE_READBACK,'):fixture+=1
  elif l.startswith(b'CABIN_FRAME,'):
   _,i,lines,h=l.strip().split(b',');out[int(i)]=(bytes.fromhex(h.decode()),int(lines),poll);poll=[]
 assert fixture==0
 return out
out={'natural_restart_readbacks':[],'replays':[]}
for p in sorted((D/'natural').glob('*/run.json')):
 info=json.loads(p.read_text());a=frames(p.parent)
 for kind,i in info['errors']:
  assert kind=='input' and a[i-1][0][65]>=72 and a[i][0][65]==0 and a[i][0][22]==0
  out['natural_restart_readbacks'].append(dict(lane=p.parent.name,frame=i,previous_dead=a[i-1][0][65],dead=a[i][0][65],tick=a[i][0][22]))
for q in json.loads((D/'replay_plan.json').read_text()):
 p=V/'runs'/q['tag'];info=json.loads((p/'run.json').read_text());assert info['complete'] and info['fixture']=='-' and (p/'loaded.bin').read_bytes()==m.ROM
 a=frames(p);b=frames(D/'natural'/q['lane']);target=q['target'];start=q['source_frame'] if q['branch'] else target+1
 # compare RAM, lines, relative timer poll values (not absolute host timestamps)
 for i in range(4,start):
  assert a[i][:2]==b[i][:2] and [x[1:] for x in a[i][2]]==[x[1:] for x in b[i][2]],(q['tag'],i)
 assert a[target-1][0].hex()==q['pre'] and a[target][0].hex()==q['post'];assert a[target][1]==262 and [x[1] for x in a[target][2]]==q['expected'][:2]
 assert not any(x[3]&128 for x in a[target][2]);times={}
 with gzip.open(p/'native-frames.gz','rb') as f:
  size=struct.unpack('<I',f.read(4))[0];assert size==51200
  while h:=f.read(24):
   i,cy,samples=struct.unpack('<QQQ',h);times[i]=(cy,samples);assert len(f.read(size))==size
 assert times[target][0]-times[target-1][0]==19912
 tape=(D/'replays'/(q['tag']+'.tape')).read_bytes();assert hashlib.sha256(tape).hexdigest()==q['tape_sha']
 # Replay starts at frame 2; OS input command at frame n uses tape index n-3.
 for i in (target-1,target):
  j=i-3;assert (a[i][0][29],int(not a[i][0][110]&128))==(tape[2*j]&15,tape[2*j+1]),(i,a[i][0][29],a[i][0][110],tape[2*j:2*j+2])
 out['replays'].append(dict(tag=q['tag'],target=target,prefix_equal=start-4,ram128_exact=True,vb=q['expected'][0],os=q['expected'][1],lines=262,period=19912,timeout=False,actual_input=True,observer=info['observer_sha']))
(D/'replay_check.json').write_text(json.dumps(out,indent=2));print('restart readbacks',len(out['natural_restart_readbacks']));print(json.dumps(out['replays'],indent=2))
