#!/usr/bin/env python3
"""Read exact native cold-start traces, compare control pairs and isolate startup
register differences. Full raw System::peek includes host/observer reads; the
CPU instruction trace uses RR_S/RR_OP/RR_E and opcode-fetch cycle."""
import argparse,hashlib,gzip,json,collections,itertools,struct
from pathlib import Path
if not __debug__:raise RuntimeError('assertions required')
p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('output',type=Path);a=p.parse_args();a.output.mkdir(exist_ok=True,parents=True)
H={'RR1':'55c27a232e360de1e398155a4df8f60d42d7a614ce4be3f6c3dc16935ab3bb3b','SAFE':'e68b9858d9837077f84c4cbcda27980917c4b71530e2b7ee20e7249a46d734f8'}
sha=lambda b:hashlib.sha256(b).hexdigest()
manifest={}
for l in (a.root/'SHA256SUMS.txt').read_text().splitlines():
 h,n=l.split(None,1);n=n.strip().removeprefix('./');assert n not in manifest;manifest[n]=h
assert set(manifest)==set(str(x.relative_to(a.root)) for x in a.root.rglob('*') if x.is_file() and x.name!='SHA256SUMS.txt')
for n,h in manifest.items():
 with (a.root/n).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,n

def fnv(h,*values):
 for value in values:
  for byte in int(value).to_bytes(8,'little'):h=((h^byte)*1099511628211)&((1<<64)-1)
 return h
FNV=14695981039346656037

def arm(d):
 rom=(d/'loaded.bin').read_bytes();assert sha(rom)==H['SAFE' if 'SAFE' in d.name else 'RR1']
 resets=[];riots=[];seeds=[];before=[];config=[];after=[];boundaries=[];trace=[];events=[];instruction=[];g=None;frame=0;h=FNV;legacy=[];frames=[];outside=[];holes=[];markers={};bus_hash=hashlib.sha256();raw_hash=hashlib.sha256();inputtape=(d/'receipt.bin').read_bytes();assert inputtape and len(inputtape)%2==0
 # Save complete exact records in evidence archive, not just digest.
 with gzip.open(d/'tia.log.gz','rt') as f:
  for l in f:
   s=l.strip().split(',');tag=s[0]
   if tag=='RR_RESET_BEFORE':before.append(s[1:]);continue
   if tag=='RR_RESET_SEED':seeds.append(s[1:]);continue
   if tag=='RR_CPU_CONFIG':config.append(s[1:]);continue
   if tag=='RR_CPU_RESET':resets.append(s[1:]);continue
   if tag=='RR_RIOT_RESET':riots.append(s[1:]);continue
   if tag=='RR_RESET_AFTER':after.append(s[1:]);continue
   if tag=='RR_BOUNDARY':
    frame=int(s[1]);boundaries.append(frame);legacy.append(f'{h:016x}');h=FNV
    if frame==4:break
   if tag in ('RR_R','RR_W'):
    raw_hash.update(l.encode());addr=int(s[2],16);val=int(s[3],16);bank=int(s[4]);cy=int(s[1]);
    if addr&0x1000 and ((bank==1 and 0x43c<=addr&0xfff<=0x53b) or (bank==2 and 0x023<=addr&0xfff<=0xba2)):holes.append(s)
    if g is not None:g['bus'].append(s)
    else:outside.append(s)
   elif tag=='RR_S':
    assert g is None
    cy=int(s[1]);pc,A,X,Y,P,SP=(int(x,16) for x in s[2:8]);bank=int(s[8]);g={'frame':frame+1,'pre':[cy,pc,A,X,Y,P,SP,bank],'op':None,'bus':[]}
   elif tag=='RR_OP':
    assert g is not None and g['op'] is None
    g['op']=int(s[1],16);pre=g['pre'];c,pc,A,X,Y,P,SP,bank=pre
    matches=[t for t in g['bus'] if t[0]=='RR_R' and int(t[2],16)==pc and int(t[3],16)==g['op'] and int(t[1])>=c]
    assert matches,(d.name,g)
    opcy=int(matches[-1][1]);g['opcycle']=opcy;g['digest_frame']=frame+1;h=fnv(h,pc,g['op'],A,X,Y,SP,opcy)
   elif tag=='RR_E':
    assert g is not None and g['op'] is not None
    g['post']=[int(s[1]),*(int(x,16) for x in s[2:8]),int(s[8])];instruction.append(g);g=None
   elif tag in ('CABIN_FRAME','GR_VISIBLE','VERIFY_TIA_UPDATED','HEALTH_TIMINT','CABIN_AUDIO','CABIN_SYNC','CABIN_BLANK','CABIN_CLATCH'):
    events.append(l.strip())
    if tag=='CABIN_FRAME':frames.append(s[1:])
 # fourth boundary may be inside last instruction; record incomplete separately.
 assert boundaries==[1,2,3,4] and len(resets)==len(riots)==len(seeds)==len(config)==len(after)==1 and len(bytes.fromhex(riots[0][2]))==128
 assert config[0][1:] == ['AXYP','0']
 statefiles={x.name:sha(x.read_bytes()) for x in sorted(d.glob('reset-1-*.bin'))};assert len(statefiles)==5
 # Four sealed native frames, full actual PCM segment, all markers.
 nf=gzip.decompress((d/'native-frames.gz').read_bytes());mask=gzip.decompress((d/'p1-mask.gz').read_bytes());assert nf[:4]==struct.pack('<I',51200) and len(nf)==4+4*(24+51200) and len(mask)==4*(8+51200)
 sample=struct.unpack_from('<QQQ',nf,4+3*(24+51200))[2];pcm=(d/'native-audio.s16').read_bytes();assert len(pcm)>=sample*2
 # preserve separately capture and full instruction records, excluding host-dependent seed before override from functional comparison.
 return dict(name=d.name,seed_before=before[0],seed=seeds[0],cpu=resets[0],riot=riots[0],config=config[0],reset_after=after[0],device_sha=statefiles,ins=instruction,incomplete=g,outside=outside,legacy=legacy,holes=holes,events=events,frames=frames,tape=inputtape.hex(),pixel_period_sha=sha(nf),mask_sha=sha(mask),pcm_sha=sha(pcm[:sample*2]),samples=sample,raw_bus_sha=raw_hash.hexdigest(),loaded_sha=sha(rom))
D={d.name:arm(d) for d in sorted(a.root.iterdir()) if d.is_dir() and not d.name.startswith('fixture-')}
assert len(D)==12
pairs=[];minimal=[]
def compare(x,y):
 i,j=x['ins'],y['ins'];assert len(i)==len(j),(x['name'],y['name'],len(i),len(j))
 path_equal=all((u['pre'][0:2],u['pre'][-1],u['op'],u['opcycle'],u['post'][0:2],u['post'][-1])==(v['pre'][0:2],v['pre'][-1],v['op'],v['opcycle'],v['post'][0:2],v['post'][-1]) for u,v in zip(i,j))
 reg=[k for k,(u,v) in enumerate(zip(i,j)) if u['pre']!=v['pre'] or u['post']!=v['post']]
 bus=[k for k,(u,v) in enumerate(zip(i,j)) if u['bus']!=v['bus']]
 # compare real memory writes independently (host reads may legitimately differ before reset clears RAM).
 writes=[k for k,(u,v) in enumerate(zip(i,j)) if [s[:7]+s[8:] for s in u['bus'] if s[0]=='RR_W']!=[s[:7]+s[8:] for s in v['bus'] if s[0]=='RR_W']]
 write_bus_latch_diffs=[k for k,(u,v) in enumerate(zip(i,j)) if [s for s in u['bus'] if s[0]=='RR_W']!=[s for s in v['bus'] if s[0]=='RR_W']]
 mism=[n+1 for n,(u,v) in enumerate(zip(x['legacy'],y['legacy'])) if u!=v]
 diff_device=[k for k,v in x['device_sha'].items() if v!=y['device_sha'][k]]
 fields=['cycle','PC','A','X','Y','P','SP','bank'];diff_fields={f:[n for n,(u,v) in enumerate(zip(i,j)) if u['pre'][k]!=v['pre'][k] or u['post'][k]!=v['post'][k]] for k,f in enumerate(fields)}
 last_by_field={f:dict(count=len(ns),last_instruction=ns[-1]+1,last_pre=i[ns[-1]]['pre'],last_post=i[ns[-1]]['post'],other_pre=j[ns[-1]]['pre'],other_post=j[ns[-1]]['post'],opcode=i[ns[-1]]['op']) for f,ns in diff_fields.items() if ns}
 o=dict(pair=[x['name'],y['name']],complete_instructions=len(i),path_cycle_equal=path_equal,register_diff_count=len(reg),first_register_diff=reg[0]+1 if reg else None,last_register_diff=reg[-1]+1 if reg else None,bus_diff_count=len(bus),first_bus_diff=bus[0]+1 if bus else None,last_bus_diff=bus[-1]+1 if bus else None,write_diff_count=len(writes),write_old_bus_diff_count=len(write_bus_latch_diffs),legacy_digest_diff_frames=mism,device_differences=diff_device,initial_outside_reads_equal=x['outside']==y['outside'],raw_bus_sha_equal=x['raw_bus_sha']==y['raw_bus_sha'],full_tia_events_equal=x['events']==y['events'],frame_state_equal=x['frames']==y['frames'],tape_equal=x['tape']==y['tape'],pixels_periods_equal=x['pixel_period_sha']==y['pixel_period_sha'],mask_equal=x['mask_sha']==y['mask_sha'],pcm_equal=x['pcm_sha']==y['pcm_sha'],incomplete_equal=x['incomplete']==y['incomplete'],last_by_field=last_by_field)
 if reg or bus:
  picks=sorted(set(range(8))|set(n for k in (reg[:1]+reg[-1:]+bus[:1]+bus[-1:]) for n in range(max(0,k-2),min(len(i),k+3))))
  minimal.append(dict(pair=o['pair'],instructions=[dict(ordinal=k+1,left=i[k],right=j[k]) for k in picks]))
 pairs.append(o);return o
for seed in ('12345','98765','normal'):
 for l,r in itertools.combinations(('RR1a','RR1b','SAFEa','SAFEb'),2):
  q=compare(D[seed+'-'+l],D[seed+'-'+r])
  print(q['pair'],{k:v for k,v in q.items() if k not in ('pair','last_by_field')},flush=True)
  if seed!='normal':assert q['path_cycle_equal'] and q['register_diff_count']==q['bus_diff_count']==0 and not q['device_differences'] and q['full_tia_events_equal'] and q['tape_equal'] and q['pixels_periods_equal'] and q['mask_equal'] and q['pcm_equal'] and q['initial_outside_reads_equal'] and q['incomplete_equal'],q
# Confirm that all varying pairs have identical actual write addresses, values and cycles.
for q in pairs:
 assert q['path_cycle_equal'] and q['write_diff_count']==0 and q['full_tia_events_equal'] and q['frame_state_equal'] and q['tape_equal'] and q['pixels_periods_equal'] and q['mask_equal'] and q['pcm_equal'],q
 if q['pair'][0].startswith('normal-'):
  assert set(q['legacy_digest_diff_frames'])<={1,2} and (q['last_register_diff'] or 0)<=728 and (q['last_bus_diff'] or 0)<=390,q
# Cross-seed matched comparison, deterministic deliberate variation
for l,r in [('12345-RR1a','98765-RR1a'),('12345-SAFEa','98765-SAFEa')]:compare(D[l],D[r])
# Reproduce exact time-seeded unsigned-32 PRNG sequence for each arm: 128 RAM, RIOT timer, A/X/Y/P.
for name,v in D.items():
 seed=int(v['seed'][1]);vals=[]
 for _ in range(133):
  seed=((seed*2416+374441)&0xffffffff)%1771875;vals.append(seed)
 assert bytes(x&255 for x in vals[:128]).hex()==v['riot'][2]
 assert vals[128]&255==int(v['riot'][0]) and vals[128]==int(v['riot'][1])
 regs=[x&255 for x in vals[129:]];regs[-1]|=0x30
 assert [f'{x:02x}' for x in regs]==v['cpu'][2:6] and seed==int(v['reset_after'][1])
 # Observe no timer read before the game's first TIM64T write; no Y-consuming opcode before first LDY.
 allbus=[s for q in v['ins'] for s in q['bus']];timer=[s for s in allbus if int(s[2],16) in (0x284,0x285,0x294,0x295,0x296,0x297,0x286)]
 assert timer[0][:4]==['RR_W','2165','0296','2b']
 assert v['ins'][727]['pre'][1]==0xf0b2 and v['ins'][727]['op']==0xa0 and v['ins'][727]['post'][4]==0x63
 y_consumers={0x98,0x84,0x8c,0x94,0x88,0xc8,0xc0,0xc4,0xcc,0xb1,0x11,0x31,0x51,0x71,0x91,0xd1,0xf1,0x19,0x39,0x59,0x79,0x99,0xb9,0xd9,0xf9,0xb6,0xbe,0x96}
 assert not any(q['op'] in y_consumers for q in v['ins'][:727])
 v['prng_reproduced']=True
result={'manifest_entries':len(manifest),'arms':{k:{kk:vv for kk,vv in v.items() if kk not in ('ins','incomplete','outside','events','frames')}|{'complete_instructions':len(v['ins']),'outside_read_count':len(v['outside']),'hole_count':len(v['holes']),'incomplete_instruction':v['incomplete']} for k,v in D.items()},'pairs':pairs,'controlled_seed_pairs':12,'normal_pairs':6,'cross_seed_pairs':2}
(a.output/'startup-results.json').write_text(json.dumps(result,indent=2));(a.output/'startup-minimal-traces.json').write_text(json.dumps(minimal,indent=2));print('STARTUP_READBACK_COMPLETE')
