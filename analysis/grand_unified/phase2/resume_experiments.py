from pathlib import Path
import subprocess,hashlib,json,random,itertools,collections
D=Path(__file__).resolve().parent;B=D/'reference/fullgame/build';R=(B/'TheCabin_NTSC_F6.bin').read_bytes();assert hashlib.sha256(R).hexdigest()=='743165a988654031113feb2e841dbdb96df4e1efa871d94ba0e78da119af28b6'
DASM='/mnt/data/phase2/kit/kit/bin/dasm'
out=D/'resume_variants';out.mkdir(exist_ok=True)
def variant(name,bank,fragments):
 p=out/name;p.mkdir(exist_ok=True);r=bytearray(R);rec=[]
 for i,(start,end,source) in enumerate(fragments):
  stem=f'fragment{i}';a=p/(stem+'.asm');a.write_text(f'        processor 6502\n        org ${start:04x}\n'+source+f'        if * > ${end:04x}\n        err\n        endif\n        ds ${end:04x}-*,$EA\n')
  with (p/(stem+'.log')).open('wb') as l:subprocess.run([DASM,a.name,'-f3','-o'+stem+'.bin','-l'+stem+'.lst','-s'+stem+'.sym'],cwd=p,stdout=l,stderr=subprocess.STDOUT,check=True)
  b=(p/(stem+'.bin')).read_bytes();assert len(b)==end-start;off=bank*4096+start-0xf000;r[off:off+len(b)]=b;rec.append([start,end])
 # Independent from all other variants: no combined test image.
 (p/'diagnostic.bin').write_bytes(r);return dict(name=name,bank=bank,fragments=rec,sha=hashlib.sha256(r).hexdigest(),changed=sum(x!=y for x,y in zip(r,R)))
V=[]
V.append(variant('cool_fast',3,[(0xf3f5,0xf3fc,'        jmp $F457\n')]))
V.append(variant('cool_neutral',3,[(0xf3f5,0xf3fc,'        lda $94\n        nop\n        jmp $F457\n')]))
# Early guard in unreachable MonsterPick; four tables in old C1 bias block.
# For other aims Y=$FF cannot match legal GirlY. Difference of GirlX-min wraps and rejects below min.
V.append(variant('edge_early',3,[(0xfaa4,0xfaa7,'        jmp $F574\n'),(0xf574,0xf593,'''        ldx $99
        lda $8D
        and $F339,x
        cmp $F341,x
        bne KeepAxe
        lda $8C
        sec
        sbc $F349,x
        cmp $F351,x
        bcs KeepAxe
        jmp $FAD6
KeepAxe
        jmp $F5D0
'''),(0xf339,0xf359,'''        byte $FF,$FF,$FF,$FF,$FE,$FE,$FF,$FE
        byte $FF,$FF,$FF,1,30,40,$FF,40
        byte 0,0,0,0,94,93,0,0
        byte 0,0,0,97,1,2,0,1
''')]))
# Extra unreachable blocks. No combining even within the same bank. Exclude CLAxeGroup diagnostic ABI and existing NOP padding from recovery recommendation until separate review.
regions=[('cutservice',1,0xf0d8,0xf0e2),('pairjump',1,0xf226,0xf22a),('oldwait',3,0xf07e,0xf081),('oldbias',3,0xf339,0xf369),('waitnop',3,0xf466,0xf46d),('waitnop2',3,0xf47e,0xf480),('monsterpick',3,0xf574,0xf593),('waitnop3',3,0xf86a,0xf872),('axeabi',3,0xfbfc,0xfbff)]
for n,bank,start,end in regions:
 off=bank*4096+start-0xf000; data=R[off:off+end-start];v=bytes(x^255 for x in data);V.append(variant(n,bank,[(start,end,'        byte '+','.join(f'${x:02x}' for x in v)+'\n')]))
(D/'resume_variants.json').write_text(json.dumps(V,indent=2));print(V)
# fixture grid: all 105 observed phase1 empty coordinates, all 6 phases, five HP/stun contexts. Plus neighborhood/ordinary negatives sampled deterministically across all 8 aims.
J=json.loads((D/'geometry_audit.json').read_text());empty={(x,y,a) for j in J if j['phase']==1 for x,y,a,s in j['empty']};assert len(empty)==105
G=D/'cp1/gfx/evidence';j=json.loads((G/'fixtures.json').read_text());raw=(G/'fixtures.bin').read_bytes();k=next(i for i,v in enumerate(j) if v['label']=='edge' and v['girl']==[48,1] and v['aim']==3);seed=bytearray(raw[k*117:(k+1)*117]);assert seed[0x90-128]==1 and seed[0xb8-128]==0 and seed[0xdd-128]==6
contexts=[(3,3,0,0),(3,0,0,5),(0,3,5,0),(0,0,5,5),(0,0,0,0)]
neg=set()
for x,y,a in empty:
 for dx,dy in [(-1,0),(1,0),(0,-1),(0,1)]:
  xx,yy=x+dx,y+dy
  if 0<=xx<=96 and 0<=yy<=88 and (xx,yy,a) not in empty:neg.add((xx,yy,a))
# Limit neighborhoods through systematic sampling across phases, plus all aims with legal corners/zone boundaries.
neg.update((x,y,a) for a in range(8) for x in (0,1,48,93,94,96) for y in (0,1,2,29,30,31,32,39,40,41,42,87,88) if (x,y,a) not in empty)
neg=sorted(neg);rng=random.Random(7413672);rng.shuffle(neg);neg=neg[:286]
fixtures=[]; meta=[]
def add(x,y,a,s,c,positive):
 z=bytearray(seed); z[0x8c-128]=x;z[0x8d-128]=y;z[0x99-128]=z[0x97-128]=a;z[0xdd-128]=s; hp0,hp1,st0,st1=contexts[c]
 z[0xc5-128]=hp0;z[0xc6-128]=hp1;z[0xd3-128]=st0;z[0xd4-128]=st1;z[0xcb-128]=0 if hp0 else 10;z[0xcc-128]=0 if hp1 else 10
 z[0x8e-128]=hp0;z[0x8f-128]=hp1
 fixtures.append(bytes(z));meta.append(dict(x=x,y=y,aim=a,phase=s,context=c,positive=positive))
for x,y,a in sorted(empty):
 for s in range(1,7):
  for c in range(len(contexts)):add(x,y,a,s,c,True)
for i,(x,y,a) in enumerate(neg):
 for s in range(1,7):add(x,y,a,s,(i+s)%5,False)
(D/'edge_resume_fixtures.bin').write_bytes(b''.join(fixtures));(D/'edge_resume_fixtures.json').write_text(json.dumps(meta,indent=1));print('fixture count',len(meta),sum(v['positive'] for v in meta))
