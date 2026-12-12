"""Check isolated rapid-hit examples using frozen 6502 full-frame model only."""
import json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parent/'audit'));import model as m
w=next(q for q in json.loads((D.parent/'audit/predecessor_native.json').read_text()) if q['tag']=='rr3' and q['mode']=='normal' and q['n']==12);source=bytes.fromhex(w['pre']);examples=json.loads((D/'rapid_hits.json').read_text());joy=[7,11,13,14,5,6,9,10];out=[]
for slot in (0,1):
 e=examples[str(slot)]['example'];a=bytearray(source);a[2:4]=b'\0\0';a[4:6]=bytes([a[0],a[1]+12]);a[6:8]=b'\0\0';a[8:10]=bytes([100,100]);a[12:14]=bytes(e['girl']);a[19]=a[93]=a[92]=a[65]=0;a[22]=e['first_tick'];a[23]=e['first_aim'];a[69:71]=b'\0\0';a[69+slot]=5;a[71+slot],a[73+slot]=e['monster'];a[75:77]=bytes([255,255]);a[77:79]=b'\0\0';a[83:85]=b'\0\0';a[85+slot]=e['reflect'];a[91]=8 if e['first_aim'] in (1,6,7) else 0;a[110]=12;a[111]=0;a[29]=joy[e['first_aim']];steps=[]
 for i in range(e['gap']+1):
  c=m.CPU();j=joy[e['second_aim']]*16+15;fire=12 if i==e['gap']-1 else 140;before=bytes(a);res=c.full(a,j,63,fire);a=bytes(c.mem[128:256]);steps.append(dict(frame=i,model=res,pre=before.hex(),post=a.hex(),hp=a[69+slot],dead=a[65],knock=a[87+slot],monster=[a[71+slot],a[73+slot]],stun=a[83+slot],girl=list(a[12:14]),aim=a[23],swing=a[93]))
 assert steps[0]['hp']==4 and steps[-1]['hp']==3 and not any(s['dead'] for s in steps),steps
 assert steps[-1]['knock']==e['second_knock'] and steps[-1]['monster']==e['after_second'];out.append(dict(slot=slot,steps=steps))
(D/'rapid_model.json').write_text(json.dumps(out,indent=2));print([(x['slot'],[(s['frame'],s['hp'],s['knock'],s['monster'],s['dead']) for s in x['steps']]) for x in out])
