"""Read-only search of preserved input-only native G6 histories."""
import csv,gzip,hashlib,io,json,sys,zipfile
from collections import Counter
from pathlib import Path
src,output=map(Path,sys.argv[1:3])
output.mkdir(parents=True,exist_ok=True)
sha='e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796'
names=('PACHINKO_REFERENCE_NATIVE','PACHINKO_NATIVE','CLOSURE_NATIVE')
fields={'base':(128,2),'length':(130,2),'timer':(136,2),'drag':(145,2),'girl':(140,2),
        'cool':(148,1),'tick':(150,1),'sound':(222,2),'clock':(194,3),'hp':(197,2),
        'mx':(199,2),'my':(201,2),'door_timer':(203,2),'door':(205,2),'speed':(207,2),
        'speed_acc':(209,2),'frac':(217,2),'swing':(221,1),'flag':(184,1)}
def values(r):
    return {k:list(r[i-128:i-128+n]) for k,(i,n) in fields.items()}
lanes=[]
rows=[]
for path in sorted(src.glob('*.zip')):
    if not any(n in path.name for n in names):
        continue
    with zipfile.ZipFile(path) as z:
        prefix='natural/'
        if prefix+'tia.log.gz' not in z.namelist():
            continue
        assert hashlib.sha256(z.read(prefix+'TheCabin_NTSC_F6.bin')).hexdigest()==sha
        counts=Counter()
        before=None; visible=None; polls=[]
        selected=({int(x['frame']) for x in csv.DictReader(io.StringIO(z.read(prefix+'frame-manifest.csv').decode()))})
        for l in gzip.decompress(z.read(prefix+'tia.log.gz')).decode().splitlines():
            if l.startswith('CABIN_FIXTURE,'): raise ValueError(f'not natural: {path}')
            if l.startswith('GR_VISIBLE,'):visible=bytes.fromhex(l.split(',')[1])
            if l.startswith('HEALTH_TIMINT,'):polls.append(tuple(map(int,l.split(',')[1:])))
            if not l.startswith('CABIN_FRAME,'):continue
            _,num,scan,ram=l.split(',')
            r=bytes.fromhex(ram);n=int(num)
            local_polls=polls;polls=[]
            v=values(visible) if visible else None
            visible=None
            if n not in selected or before is None:
                before=r;continue
            if len(local_polls)!=2 or not v:
                counts['missing']+=1
                before=r;continue
            assert int(scan)==262
            counts.update({'complete':1,'max_not_additive':0})
            for q in (r,):
                d=values(q)
                counts['monster_slot_samples']+=2
                counts['positive_door_timer_while_live']+=sum(bool(h and t) for h,t in zip(d['hp'],d['door_timer']))
                if not q[65] and d['swing'][0]:
                    counts['positive_live_swing']+=1
                    counts['swing_disagreements']+=d['cool'][0]!=d['swing'][0]+8
            item={'lane':path.stem,'frame':n,'actual_lines':int(scan),'vb':local_polls[0][1],'os':local_polls[1][1],
                  'timint_os':local_polls[1][3],'visible':v,'after':d,'before_hex':before.hex(),'after_hex':r.hex()}
            counts['two_living_vines_and_two_living_monsters']+=bool(not r[65] and all(v['hp']) and all(v['length']))
            rows.append(item);before=r
        lanes.append({'lane':path.stem,**counts})
rows.sort(key=lambda x:x['os'],reverse=True)
def score(r):
    v=r['visible']
    return (int(all(v['hp'])),int(all(v['length'])),int(v['base']==[32,128]),
            min(v['length'][0],39)+min(v['length'][1],43),r['os'])
nearest=sorted(rows,key=score,reverse=True)[:10]
counts=Counter()
for lane in lanes:
    counts.update({k:v for k,v in lane.items() if isinstance(v,int)})
summary=dict(counts=dict(counts),lanes=lanes,highest_overscan=rows[:12],nearest_geometry=nearest,
             over2150=sum(x['os']>2150 for x in rows),max_vblank=max(r['vb'] for r in rows),
             widest_clock=max(r['visible']['clock'] for r in rows))
(output/'natural-summary.json').write_text(json.dumps(summary,indent=2))
with (output/'natural-states.csv.gz').open('wb') as file:
    with gzip.GzipFile(fileobj=file,mode='wb',mtime=0) as compressed:
        compressed.write(('lane,frame,overscan,vblank,before_hex,after_hex\n'+'\n'.join(','.join(str(r[k]) for k in ('lane','frame','os','vb','before_hex','after_hex')) for r in rows)+'\n').encode())
for r in rows[:1]+nearest[:1]:
    with zipfile.ZipFile(src/(r['lane']+'.zip')) as z:
        p=prefix+'controller-input.bin'
        if p in z.namelist(): (output/(r['lane']+'-controller.bin')).write_bytes(z.read(p))
print({k:v for k,v in summary.items() if k not in ('lanes','highest_overscan','nearest_geometry')})
for r in [rows[0],nearest[0]]:
    print(r['lane'],r['frame'],r['os'],r['vb'],r['visible'])
