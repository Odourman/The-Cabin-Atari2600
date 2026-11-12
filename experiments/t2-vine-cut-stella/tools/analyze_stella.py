#!/usr/bin/env python3
"""Check native Stella snapshots against independent geometry; report timing honestly."""
from pathlib import Path
import json,collections,hashlib,importlib.util
R=Path(__file__).resolve().parents[1];O=R/'evidence/stella'
spec=importlib.util.spec_from_file_location('oracle',R/'tools/test_cpu.py')
# Import only definitions: running the test suite is a separate command.
source=(R/'tools/test_cpu.py').read_text()
# Load oracle definitions with shared globals; tests execute separately.
ns={'__file__':str(R/'tools/test_cpu.py')};exec(source[:source.index('rows=[];maxdepth=0')],ns)
fix=ns['FIX'];bitmap=ns['bitmap'];strip=ns['strip'];rows=[];snapshots_checked=0;global_min_sp=255
for cmd in json.loads((O/'commands.json').read_text()):
 d=O/cmd['name'];frames={};points=[]
 for line in (d/'raw.log').read_text().splitlines():
  q=line.split(',')
  if q[0]=='CUT_FRAME':frames[int(q[1])]={'scanlines':int(q[2]),'ram':list(bytes.fromhex(q[3]))}
  if q[0]=='CUT_PC':
   points.append({'frame':int(q[1]),'cycles':int(q[2]),'bank':int(q[3]),'pc':q[4],'name':q[5],'sp':int(q[6]),'min_sp':int(q[7]),'a':int(q[8]),'x':int(q[9]),'command':int(q[10]),'lengths':[int(q[11]),int(q[12])],'girl_block':int(q[13]),'scanline':int(q[14])});global_min_sp=min(global_min_sp,int(q[7]))
 for f,state in frames.items():
  b=state['ram']
  if f==1 or b[0x10]==1:continue # initial/reset loader pending, not a published world
  fi=b[15];assert fi<5
  paths=[fix['paths'][fi][o][:b[0x4a+o]] for o in range(2)]
  assert b[0x4e:0x6c]==bitmap(paths),(cmd['name'],f,'bitmap')
  for o,p in enumerate(paths):
   assert b[0x44+o]==(p[-1][1] if p else 255),(cmd['name'],f,'tip row')
   if p:assert b[0x42+o]==p[-1][0]
  expected=sum(strip(b[0],b[2],v,paths)*bit for v,bit in enumerate([8,4,2,1]));assert b[0x2f]==expected,(cmd['name'],f,'girl cache',b[0x2f],expected)
  for o in range(2):assert b[0x2d+o]==strip(b[0x21+o],b[0x23+o],b[0x27+o],paths)
  snapshots_checked+=1
 syncs=[p for p in points if p['name']=='Frame']
 periods=[{'start_cycles':a['cycles'],'end_cycles':b['cycles'],'cpu_cycles':b['cycles']-a['cycles'],'line_equivalent_from_cycles':(b['cycles']-a['cycles'])/76} for a,b in zip(syncs[1:],syncs[2:])]
 cut_rows=[];entry=None;timer=None;work=[]
 for p in points:
  if p['name']=='OverscanTimerStarted':timer=p
  if p['name']=='DiagnosticTransaction':entry=p
  if p['name']=='AfterVines' and entry:
   row={'input_frame':entry['frame'],'transaction_plus_return_bridge_cycles':p['cycles']-entry['cycles'],'transaction_entry_cycles':entry['cycles'],'command':entry['command'],'lengths_after':p['lengths'],'girl_block_after':p['girl_block']}
   if entry['command']==2:cut_rows.append(row)
   entry=None
  if p['name']=='AfterDiagRender' and timer:
   row={'input_frame':timer['frame'],'cycles_from_timer_write_to_descriptors_ready':p['cycles']-timer['cycles']}
   work.append(row);timer=None
 # Identify cut as actual ROM input request, not individual deleted-cell calls.
 if cmd['owner']>=0:
  assert len(cut_rows)==1,(cmd['name'],'one press')
  event=cut_rows[0];after=event['lengths_after'];assert after[cmd['owner']]==cmd['cut_index'],(cmd['name'],after,cmd['cut_index']);assert after[1-cmd['owner']]==fix['initial_lengths'][cmd['fixture']][1-cmd['owner']]
  f=event['input_frame'];post=frames[f+1]['ram'];pre=frames[f]['ram'];assert post[0]==pre[0] and post[2]==pre[2]
  event['observed_complete_frame_scanlines_near_cut']={str(i):frames[i]['scanlines'] for i in range(f,f+5) if i in frames}
  event['world_before']={'lengths':pre[0x4a:0x4c],'tips':list(zip(pre[0x42:0x44],pre[0x44:0x46])),'girl_block':pre[0x2f],'monster_block':pre[0x2d:0x2f],'bitmap':pre[0x4e:0x6c]}
  event['world_after']={'lengths':post[0x4a:0x4c],'tips':list(zip(post[0x42:0x44],post[0x44:0x46])),'girl_block':post[0x2f],'monster_block':post[0x2d:0x2f],'bitmap':post[0x4e:0x6c]}
  event['rom_loop_period_containing_cut']=next(x for x in periods if x['start_cycles']<=event['transaction_entry_cycles']<x['end_cycles'])
  event['work_cycles_to_render_descriptors_ready']=next(x['cycles_from_timer_write_to_descriptors_ready'] for x in work if x['input_frame']==f)
  event['cut_and_next_visible_frame_262']=all(frames[i]['scanlines']==262 for i in [f+1,f+2] if i in frames)
 if cmd['name']=='collision':
  for f in range(49,69):assert frames[f]['ram'][0]==72,(f,'blocked move')
  assert frames[110]['ram'][0]==92
 if cmd['name']=='hold-fire':assert len(cut_rows)==1
 if cmd['name']=='two-cuts':assert len(cut_rows)==2
 if cmd['name']=='game-reset':assert frames[57]['ram'][0:3:2]==[76,90] and frames[57]['ram'][0x4a:0x4c]==[4,4]
 if cmd['name']=='miss':assert cut_rows[0]['lengths_after']==[4,4]
 histogram=dict(collections.Counter(v['scanlines'] for f,v in frames.items() if f>=2))
 row={'rom_loop_period_cycles_histogram_excluding_first_interval':dict(collections.Counter(q['cpu_cycles'] for q in periods)),'name':cmd['name'],'frames':len(frames),'complete_frame_scanline_histogram_excluding_power_on_fragment':histogram,'max_native_stack_bytes':255-min(p['min_sp'] for p in points),'input_events':cut_rows,'max_work_cycles_to_descriptors_ready':max(x['cycles_from_timer_write_to_descriptors_ready'] for x in work)}
 rows.append(row)
res={'rom_sha256':hashlib.sha256((R/'build/TheCabin_NTSC_F6.bin').read_bytes()).hexdigest(),'all_world_and_cache_checks_passed':True,'checked_world_snapshots':snapshots_checked,'stella_runs':len(rows),'max_observed_native_stack_bytes':255-global_min_sp,'scope':'Patched Stella 6.7.1 real F6/6507/TIA/RIOT; deterministic controller and console input only; fixtures loaded/replayed by diagnostic ROM. Not full gameplay, not independent Verification.','overscan_timer_quantum_cycles':3520,'vblank_timer_quantum_cycles':640,'runs':rows}
(O/'summary.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items() if k!='runs'},indent=2))
for row in rows:
 if row['input_events']:
  print(row['name'],[(q['transaction_plus_return_bridge_cycles'],q.get('work_cycles_to_render_descriptors_ready'),q.get('cut_and_next_visible_frame_262')) for q in row['input_events']])
