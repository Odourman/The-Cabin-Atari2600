import gzip,hashlib,json,re,sys
from pathlib import Path
d=Path('reference/natural')
tape=d.joinpath('controller-input.bin').read_bytes()
sym={k:int(v,16) for k,v in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',Path('fullgame/build/bank3.sym').read_text(),re.M)}
def load(p):
 out={}; polls=[]
 for l in p.splitlines():
  if l.startswith('HEALTH_TIMINT,'):polls.append(list(map(int,l.split(',')[1:])))
  elif l.startswith('CABIN_FRAME,'):
   _,n,sc,b=l.split(',');out[int(n)]=(int(sc),b,polls);polls=[]
  elif l=='CABIN_INPUT_COMPLETE':break
 return out
old=load(gzip.decompress(d.joinpath('tia.log.gz').read_bytes()).decode())
if sys.argv[1]=='prepare':
 pairs=list(zip(tape[::2],tape[1::2]))
 idx=[i for i,(tag,b) in enumerate(pairs) if tag==74 and pairs[i+1][0]==70]
 pending=[n for n,(_,b,_) in old.items() if bytes.fromhex(b)[sym['GRFlags']-128]&128]
 assert len(idx)==len(pending)
 for n,i in zip(pending,idx):
  b=bytes.fromhex(old[n][1]);assert pairs[i][1]>>4==b[sym['JoyIndex']-128] and bool(pairs[i+1][1])==bool(b[sym['Input']-128]&128)
 i=idx[pending.index(3665)];assert i==18112 and pairs[i]==(74,223) and pairs[i+1]==(70,1)
 p=bytearray(tape[:2*(i+2)]);p[2*i+1]=239
 Path('evidence/alternate.bin').write_bytes(p)
 Path('evidence/anchor.json').write_text(json.dumps({'frame':3665,'original_tape_sha':hashlib.sha256(tape).hexdigest(),'modified_tape_sha':hashlib.sha256(p).hexdigest(),'changed_byte_index':2*i+1,'pre':old[3664],'original':old[3665]},indent=2))
else:
 raw=Path('evidence/natural/tia.log').read_text();assert 'CABIN_INPUT_COMPLETE' in raw and 'CABIN_INPUT_MISMATCH' not in raw and 'CABIN_FIXTURE,' not in raw
 new=load(raw);assert len(new)==3665
 for n in range(1,3665):
  assert new[n][0:2]==old[n][0:2],(n,new[n][0:2],old[n][0:2])
 sc,b,polls=new[3665];r=bytes.fromhex(b);assert sc==262 and len(polls)==2 and not (polls[0][3]|polls[1][3])&128
 assert r[sym['JoyIndex']-128]==14 and r[sym['Input']-128]&128
 result={'prefix_frames':3664,'target_frame':3665,'scanlines':sc,'ram':b,'polls':polls,'vb':polls[0][1],'os':polls[1][1],'model_expected':[943,2023]}
 Path('evidence/result.json').write_text(json.dumps(result,indent=2));print(result)
 assert [polls[0][1],polls[1][1]]==[943,2023]
