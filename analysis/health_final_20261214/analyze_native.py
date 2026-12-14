#!/usr/bin/env python3
"""Summarize bounded full-observer traces; reject misconfigured difficulty."""
import collections,hashlib,json,sys
from pathlib import Path
for p in map(Path,sys.argv[1:]):
 a=collections.Counter();hist=collections.Counter();modes=collections.Counter();switches=collections.Counter();poll=[];maxes=[0,0];violations=[];frame_first=None;frame_last=None
 for l in (p/'stdout.log').open():
  if l.startswith('HEALTH_TIMINT,'):
   q=l.strip().split(',');poll.append(tuple(map(int,q[1:5])))
  elif l.startswith('H5_RIOT_INPUT,'):
   q=l.strip().split(',')
   if q[2]=='642':switches[int(q[3])]+=1
  elif l.startswith('CABIN_FRAME,'):
   _,idx,lines,h=l.strip().split(',');i=int(idx);n=int(lines);raw=bytes.fromhex(h);a['frames']+=1
   if frame_first is None:frame_first=i
   frame_last=i;hist[n]+=1
   if i>=4:
    a['mature']+=1
    if raw[64] and not raw[65]:a['live']+=1;modes[raw[116]&64]+=1
    if raw[69] and raw[70]:a['dual_monster']+=1
    if n!=262:a['bad_raster']+=1
    if len(poll)!=2:a['unpaired_polls']+=1
    else:
     for j in range(2):maxes[j]=max(maxes[j],poll[j][1])
     if poll[0][1]>2600 or poll[1][1]>2150 or ((poll[0][3]|poll[1][3])&128):violations.append([i,poll])
   poll=[]
 status=json.loads((p/'run.json').read_text());want=64 if 'expert' in p.name else 0
 result={'case':p.name,'counts':a,'scanlines':hist,'live_mode_bits':modes,'switch_values':switches,'expected_live_mode_bit':want,'first_frame':frame_first,'last_frame':frame_last,'max_vblank_overscan':maxes,'violations':violations[:10],'total_violations':len(violations),'leftover_polls':poll,'fixture':status['fixture'],'complete':status['complete'],'rom_sha':hashlib.sha256((p/'loaded.bin').read_bytes()).hexdigest()}
 print(json.dumps(result,sort_keys=True),flush=True)
 assert status['complete'] and a['live'] and set(modes)=={want} and switches and all((v&64)==want for v in switches),'wrong mode, incomplete or no live frames'
 assert a['frames']==status['requested'] and not a['bad_raster'] and not a['unpaired_polls'] and not violations,'observed frame/timer problem'
