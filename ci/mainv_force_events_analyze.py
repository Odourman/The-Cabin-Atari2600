#!/usr/bin/env python3
"""Analyze actual TIA frames from a disposable, explicitly state-injecting Stella.

State injection is a developer stress fixture, NOT natural gameplay. Results
must not be presented as independent verification or actual-hardware tests.
"""
from pathlib import Path
from collections import Counter
import json,re,csv

folder=Path('ci/forced-stella')
log=(folder/'tia-and-forced-states.log').read_text(errors='replace')
frame_lines=[(int(a),int(b)) for a,b in re.findall(r'^THECABIN_TIA_FRAME,(\d+),(\d+)$',log,re.M)]
injections=[(int(a),b) for a,b in re.findall(r'^THECABIN_FORCED_STATE,(\d+),(\w+)$',log,re.M)]
mon={}
cols=['captured','escapes','girl_block','player_x','top_tip_row','bottom_tip_row',
      'cut_cell','swing','dead','monster_hp']
for row in re.findall(r'^THECABIN_FORCED_MONITOR,([0-9,]+)$',log,re.M):
    a=[int(x) for x in row.split(',')]
    if len(a)==11:mon[a[0]]=dict(zip(cols,a[1:]))
events=[]
with (folder/'input-events.csv').open() as f:
    for x in list(csv.DictReader(f)):
        if x['frame_marker'].isdigit():
            events.append({'frame':int(x['frame_marker']),'type':x['input_event']})
bad=[{'frame':i,'lines':n} for i,n in frame_lines if i>1 and n!=262]
summary={'status':'INCOMPLETE','original_rom_sha256':'cd96d4f3bc8f229ac7fadfaaee96f08431d6f7ca00fbc122c30f80f36d43cc4d',
         'fixture':'four explicitly injected RIOT states in temporary Stella 6.7.1 only',
         'frame_count':len(frame_lines),'frame_histogram':dict(Counter(n for _,n in frame_lines)),
         'bad_frames_after_startup':bad[:40], 'bad_frame_count':len(bad),
         'forced_events':injections,'input_events':events,'capture_evidence':[],
         'axe_evidence':[],'scope':'native TIA timing under synthetic RAM setup; not a natural playthrough'}
for frame,kind in injections:
    window=[(n,mon[n]) for n in range(frame+1,min(frame+170,len(frame_lines)+1)) if n in mon]
    if 'capture' in kind:
        capture=[(n,v) for n,v in window if v['captured']==1]
        release=[(n,v) for n,v in window if v['escapes']>=3 and v['captured']==0]
        bottom=[(n,v) for n,v in window if v['bottom_tip_row']!=255]
        blocked=[(n,v) for n,v in capture if v['girl_block']!=15]
        firstcap=capture[0] if capture else None
        still=[v['player_x'] for n,v in capture if n <= firstcap[0]+28] if firstcap else []
        summary['capture_evidence'].append({'injected_frame':frame,
           'first_captured_frame':firstcap[0] if firstcap else None,
           'first_other_vine_growth_frame':bottom[0][0] if bottom else None,
           'third_press_release_frame':release[0][0] if release else None,
           'blocked_mask_errors':len(blocked),
           'player_x_during_initial_capture':sorted(set(still)),
           'monster_alive_during_capture':any(v['monster_hp']>0 for _,v in capture),
           'escaped_counts_observed':sorted(set(v['escapes'] for _,v in window))})
    else:
        later=[(n,v) for n,v in window if v['top_tip_row']<4 or v['cut_cell']!=255]
        summary['axe_evidence'].append({'injected_frame':frame,
           'first_cut_or_tip_retract_frame':later[0][0] if later else None,
           'first_change_state':later[0][1] if later else None,
           'monster_alive_during_cut_test':any(v['monster_hp']>0 for _,v in window[:70]),
           'max_swing':max((v['swing'] for _,v in window[:70]),default=0)})
summary['complete_frame_log']=len(frame_lines)>=1650 and all(i==n for n,(i,_) in enumerate(frame_lines,1))
summary['complete_state_snapshots']=len(mon)==len(frame_lines)
summary['four_injections_expected']=injections==[(200,'top_capture_with_monster'),
  (700,'top_capture_with_monster'),(1100,'axe_cut_with_monster'),(1500,'axe_cut_with_monster')]
summary['capture_pass']=len(summary['capture_evidence'])==2 and all(
  v['first_captured_frame'] is not None and
  v['first_other_vine_growth_frame'] is not None and
  v['third_press_release_frame'] is not None and
  v['blocked_mask_errors']==0 and len(v['player_x_during_initial_capture'])==1 and
  v['monster_alive_during_capture'] and {1,2,3}.issubset(set(v['escaped_counts_observed']))
  for v in summary['capture_evidence'])
summary['axe_pass']=len(summary['axe_evidence'])==2 and all(
  v['first_cut_or_tip_retract_frame'] is not None and
  v['monster_alive_during_cut_test'] and v['max_swing']>0
  for v in summary['axe_evidence'])
summary['input_pass']=sum(e['type']=='escape_down' for e in events)==6 and sum(e['type']=='axe_down' for e in events)==2
summary['status']='CONTROLLED_STELLA_STRESS_PASS' if (
  summary['complete_frame_log'] and summary['complete_state_snapshots'] and
  summary['four_injections_expected'] and not bad and
  summary['capture_pass'] and summary['axe_pass'] and summary['input_pass']) else 'CONTROLLED_STELLA_STRESS_NEEDS_REVIEW'
(folder/'forced_state_report.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2)[:14000])
assert summary['status']=='CONTROLLED_STELLA_STRESS_PASS','See raw native TIA and state logs for missing scenario or timing anomaly'
