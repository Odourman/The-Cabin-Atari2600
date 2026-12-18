from pathlib import Path
import contextlib, collections as C, gzip, io, json
# Reuse exact capture parser without rerunning its command-line aggregator.
namespace={'__file__':str(Path(__file__).with_name('audit.py'))}
source=Path(namespace['__file__']).read_text().split('jobs=json.loads',1)[0]
exec(source,namespace)
arm=namespace['arm'];gates=namespace['gates'];N=Path(__file__).resolve().parent
S=N/'scans3'
output={}
comp=[]
for csv in sorted(S.glob('oldexpert_E_TO_C_*.csv')):
 n=csv.stem.removeprefix('oldexpert_')
 a,_,_,_=arm('oldexpert_'+n);b,_,_,_=arm('newclassic_'+n)
 very=[];strict=[]
 for i in sorted(a.keys()&b.keys()):
  if i<=10:continue
  x=a[i];y=b[i];p,q=x['ram'],y['ram']
  if p[64]!=1 or q[64]!=1 or p[65]>=72 or q[65]>=72:continue
  diff={h+128 for h,(r,s) in enumerate(zip(p[:117],q[:117])) if r!=s}
  if diff-{0xf4,0x9e,0xa2}:very.append((i,[hex(z) for z in sorted(diff)]));continue
  aec={'frame':i,'audio_registers':x['audio']==y['audio'],'PCM':x['pcm']==y['pcm'],'RGB':x['rgb']==y['rgb'],'poll':x['poll']==y['poll'],'diff_RAM':[hex(z) for z in sorted(diff)]}
  strict.append(aec)
 assert strict,n
 comp.append(dict(case=n,matched_history=strict,other=very,new_gates=gates(b)))
output['old_expert_to_new_classic']=comp
res=[]
for csv in sorted(S.glob('base_result_*.csv')):
 n=csv.stem.removeprefix('base_')
 a,_,_,_=arm('base_'+n);b,s,_,_=arm('new_'+n)
 diff=[(i,o) for i in range(11,19) for o in ('rgb','pcm','audio') if a[i][o]!=b[i][o]]
 assert not diff,(n,diff)
 res.append(dict(case=n,exact_results_range=[11,18],mature_gates=gates(b),stack=s))
output['results']=res
out=N.parent/'evidence/native-extra-audit.json'
out.write_text(json.dumps(output,indent=2))
for v in comp:
 bad=[k for k in v['matched_history'] if not(k['audio_registers'] and k['PCM'] and k['RGB'])]
 print(v['case'],len(v['matched_history']),len(v['other']),bad[:3])
print([(q['case'],q['mature_gates']['vb'],q['mature_gates']['os'],q['mature_gates']['fail']) for q in res])
