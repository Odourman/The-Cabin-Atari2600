"""Z7 three-pose geometry against exact archived Z5/Z6, four equally weighted gait phases."""
import sys,re,json,hashlib,itertools
from pathlib import Path
import numpy as np
from collections import Counter
roots={k:Path(v) for k,v in zip(('Z7','Z6','Z5'),sys.argv[1:4])}
roms={};cfgs={};sym={};art={}
for k,d in roots.items():
    p=d/'TheCabin_NTSC_F6.bin';roms[k]=(p if p.exists() else d/'a.bin').read_bytes()
    assert len(roms[k])==16384
    sym[k]={m[1]:int(m[2],16)-0xf000 for m in re.finditer(r'^(\w+)\s+([0-9a-fA-F]+)',(d/'bank0.sym').read_text(),re.M)}
    cfgs[k]=json.loads((d/'monster_size.json').read_text())
    ids=cfgs[k].get('sprite_ids',[5,6]);art[k]=[list(roms[k][sym[k]['Sprite'+str(i)]:sym[k]['Sprite'+str(i)]+16]) for i in ids]
    assert all(p[::2]==p[1::2] for p in art[k])
    assert hashlib.sha256(roms[k]).hexdigest()=={'Z7':'87e3e2b07010f8c145726e1a0f35a86c1995d672ce2c7a08a592e6af0a7b049e','Z6':'f1b5b9db5010ef62dc71b0e7864cc9458bc5041e0c629577d9ebf35f4eed9e4c','Z5':'4b28535aae5b05d6158b5964c83e2f3bdddb791217b24dd5851774876b978ef1'}[k]
def rows(data,scale,phase,flip):
    return np.array([sum(((1<<scale)-1)<<(scale*c+phase) for c in range(8) if v&(128>>(7-c if flip else c))) for v in data],dtype=np.int64)
girls=[]
for i,flip in itertools.product(range(3),range(2)):
    off=sym['Z6']['Sprite'+str(i)];b=roms['Z6'][off:off+12]
    assert all(roms[k][sym[k]['Sprite'+str(i)]:sym[k]['Sprite'+str(i)]+12]==b for k in roots)
    girls.append(rows(b,1,0,flip))
gaits={k:cfgs[k].get('gait',[0,1,0,1]) for k in roots}
out={'method':'Exact assembled sprite bytes; all 4 phases (A/B/C/B versus A/B/A/B), both facings, 3 girl poses x 2 facings, same logical 8x8 axe damage rectangle. Ideal and inherited raster-phase models; not gameplay frequency or physical axe mask. Comparisons vs Z5 and Z6 at same phase.','art':{},'models':{}}
for k,ps in art.items():out['art'][k]={'gait':gaits[k],'poses':[{ 'hex':' '.join(f'{v:02X}' for v in p[::2]),'area':sum(v.bit_count()*2 for v in p),'width':2*(max(c for v in p for c in range(8) if v&(128>>c))-min(c for v in p for c in range(8) if v&(128>>c))+1),'height':len(p)} for p in ps]}
for model in ('ideal','raster'):
    out['models'][model]={}
    for kind,objects in [('body',girls),('axe',[np.full(8,255,dtype=np.int64)])]:
        h=len(objects[0]);total={k:Counter() for k in roots};phases=[]
        if model=='raster':
            ii=[(y,dy,dx) for y,dy,dx in itertools.product(range(84),range(-18,16),range(-15,8)) if 0<=y-dy<=(88 if kind=='body' else 92)]
            my,dy,dx=np.asarray(ii).T;line=np.arange(100)[None,:];display=line-my[:,None]+dy[:,None]
            src=((np.arange(100)-1)//2*2+1);src[41:43]=39;relative=src[None,:]-my[:,None];p1valid=(relative>=0)&(relative<16)&(line!=0)
        else:
            dx,dy=np.asarray(list(itertools.product(range(-15,13),range(-18,15)))).T;line=np.arange(16)[None,:];relative=np.broadcast_to(line,(len(dx),16));display=line+dy[:,None];p1valid=np.ones(relative.shape,dtype=bool)
        within=(display>=0)&(display<h);display=np.clip(display,0,h-1);relative=np.clip(relative,0,15);legal=(dx+5<8)&(dx+13>0)&(dy<h)&(dy+16>0)
        for phase in range(4):
            count={k:Counter() for k in roots}
            for flip in (0,1):
                bm={}
                for k in roots:
                    source=rows(art[k][gaits[k][phase]],2,1,flip)
                    bits=np.where(p1valid,source[relative],0)
                    bm[k]=np.where(dx[:,None]>=0,bits<<np.maximum(dx[:,None],0),bits>>np.maximum(-dx[:,None],0))
                for obj in objects:
                    hit={k:np.any(within&((v&obj[display])!=0),axis=1) for k,v in bm.items()}
                    for k,v in hit.items():
                        count[k].update(logical=int(legal.sum()),empty=int((legal&~v).sum()),outside=int((~legal&v).sum()))
                        for ref in ('Z5','Z6'):
                            count[k].update({f'new_empty_vs_{ref}':int((legal&hit[ref]&~v).sum()),f'recovered_vs_{ref}':int((legal&~hit[ref]&v).sum()),f'new_outside_vs_{ref}':int((~legal&v&~hit[ref]).sum())})
            phases.append({k:dict(v) for k,v in count.items()})
            for k,v in count.items():total[k].update(v)
        out['models'][model][kind]={'four_phase':{k:dict(v) for k,v in total.items()},'per_phase':phases,'unique_Z7':dict(sum((Counter(phases[p]['Z7']) for p in (0,1,2)),Counter()))}
Path(sys.argv[4]).write_text(json.dumps(out,indent=2)+'\n')
for model,v in out['models'].items():
    for kind,z in v.items():print(model,kind,json.dumps(z['four_phase']))
