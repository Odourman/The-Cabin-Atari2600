import json,sys,collections
from pathlib import Path
C=json.load(open('control-cases.json'))
paths=sys.argv[1:] or ['reference-build-controls.tsv','control-controls.tsv']
v,n=[[list(map(int,l.split())) for l in Path(k).read_text().splitlines()] for k in paths]
idx={(c['Mode'],c['Route'],c['Vine'],c['X'],c['Y'],c['Phase'],c['Key'],c['Fire']):i for i,c in enumerate(C)}
counts=collections.Counter()
for i,c in enumerate(C):
    a,b=v[i],n[i]
    assert len(a)==len(b)==12 and a[0]==b[0]==i
    assert a[8]==b[8]==262
    assert a[9]==b[9]==0
    assert max(a[10],b[10])<=11
    if c['Fire']:
        assert a[1:9]==b[1:9],(c,a,b)
        assert b[1:5]==[c['X'],c['Y'],128,128]
        counts['held_unchanged']+=1
        continue
    z=v[idx[(c['Mode'],c['Route'],c['Vine'],c['X'],c['Y'],0,c['Key'],0)]]
    assert b[1:5]==z[1:5] and b[6]==z[6]==c['Route'] and b[7]==z[7],(c,a,b,z)
    if c['Phase']:assert a[1:5]==[c['X'],c['Y'],128,128],(c,a)
    assert bool(b[7]&16)==bool(c['Vine']),(c,b)
    counts['release']+=1
    counts['release_ranks' if c['Vine'] else 'release_boundary' if c['X']==0 else 'release_open']+=1
    counts['old_locked_even_with_non_neutral' if c['Phase'] else 'old_armed_reference']+=1
print(json.dumps(dict(cases=len(C),counts=counts,modes=2,routines=2,directions=8),indent=2))
