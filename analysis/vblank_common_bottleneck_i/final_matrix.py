"""Combine only disjoint pre-WSYNC work deltas. No changed program execution."""
import pathlib,json,math,itertools,csv
D=pathlib.Path(__file__).parent/'results';o=json.load(open(D/'options.json'));t=json.load(open(D/'shared_axe_study.json'));b=json.load(open(D/'body_tail_study.json'));d=json.load(open(D/'door_cost.json'));w={}
for k,v in o['witnesses'].items():
 q=t['witness'][k];s=dict(v['savings']);s.update(I=q['TI']-q['T'],T=q['T'],TI=q['TI'],Q=q['AplusTI_total'],B9U=b['witnesses'][k]['B9U'],P4b_helper=22,D_exact=d['witnesses'][k]['save'],Defer=11)
 w[k]=dict(v,savings=s)
 assert s['Q']==s['Aplus'] # all four traced lookups skipped, no double count

def calc(names):
 out={}
 for k,v in w.items():
  saved=sum(v['savings'][x] for x in names);a=v['arrival']-saved;r=v['release']+76*math.ceil((a-v['release'])/76);vb=v['base']+r-v['release'];out[k]=dict(work_saved=saved,arrival=a,release=r,elapsed=vb,elapsed_saved=v['base']-vb,margin=2600-vb,arrival_slack=r-a)
 return dict(names=list(names),results=out,maxVB=max(v['elapsed'] for v in out.values()),min_margin=min(v['margin'] for v in out.values()),min_first_slack=min(v['arrival_slack'] for v in out.values()))
# R/L mutually exclusive, M/N mutually exclusive, S/Defer overlap, Q incorporates T,I,Aplus, B9U incorporates U,B.
sets=[('', 'Q'),('', 'B9U'),('', 'D'),('', 'L','R'),('', 'P4b_helper'),('', 'M','N'),('', 'S','Defer')]
allc=[calc(tuple(n for n in x if n)) for x in itertools.product(*sets)]
scenarios={name:calc(ns) for name,ns in {
 'baseline':(), 'minimal_hard_QDL':('Q','D','L'), 'QDL_plus_helper':('Q','D','L','P4b_helper'), 'QDL_B9U_helper_N':('Q','D','L','B9U','P4b_helper','N'), 'QDL_B9U_helper_S':('Q','D','L','B9U','P4b_helper','S'), 'stretch_research':('Q','B9U','D','L','P4b_helper','M','S'), 'stretch_research_generic':('Q','B9U','D','L','P4b_helper','N','S'), 'QDL_Defer':('Q','D','L','Defer')}.items()}
individual={x:calc((x,)) for x in w['normal_11']['savings']}
res=dict(witnesses=w,individual=individual,selected=scenarios,enumerated_algebraic_combinations=len(allc),min_options_hard=min(len(c['names']) for c in allc if c['maxVB']<=2600),number_hard=sum(c['maxVB']<=2600 for c in allc),number_stretch=sum(c['maxVB']<=2400 for c in allc),best_algebraic=sorted(allc,key=lambda c:(c['maxVB'],len(c['names'])))[:10],assumptions='All deltas before first Position WSYNC; fixed downstream instruction path, raster phase and bank/TIA costs. No full implementation, relocation, global WCET or reachability inference. Q and B9U depend on conditional table layouts. S, M, N code/table placement and interactions open. No double-counting between Q constituent savings or B9U. Defer and S share control flow and not combined.')
(D/'final_matrix.json').write_text(json.dumps(res,indent=2));cols=[f'{mode}_{n}' for mode in ('normal','expert') for n in (11,13,14,15)]
with open(D/'final_matrix.csv','w') as f:
 a=csv.writer(f);a.writerow(['option']+[f'{k}_{z}' for k in cols for z in ('work_saved','elapsed','margin','arrival_slack')]);
 for n,c in list(individual.items())+list(scenarios.items()):a.writerow([n]+[c['results'][k][z] for k in cols for z in ('work_saved','elapsed','margin','arrival_slack')])
for n,c in scenarios.items():print(n,c['names'],[c['results'][k]['work_saved'] for k in cols[:4]],[c['results'][k]['elapsed'] for k in cols[:4]],c['min_margin'],c['min_first_slack'])
print('all',len(allc),'hard',res['number_hard'],'stretch',res['number_stretch'],'best',res['best_algebraic'][0]['names'],res['best_algebraic'][0]['maxVB'])
