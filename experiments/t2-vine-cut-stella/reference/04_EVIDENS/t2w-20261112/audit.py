"""Check the historical source phase boundary for a candidate RIOT overlay."""
import ast
import json
from pathlib import Path
import re
import sys

source = Path(sys.argv[1])
motion = ('PrevX', 'PrevXFrac', 'PrevY', 'PrevYFrac')
vine = ('V0', 'V1', 'V2', 'V3')
references = {name: [] for name in (*motion, *vine)}
for path in sorted(source.iterdir()):
    if path.suffix not in ('.asm', '.inc') or path.name == 'ram.inc':
        continue
    for i, raw in enumerate(path.read_text().splitlines(), 1):
        line = raw.split(';', 1)[0].strip()
        for name in references:
            if re.search(rf'\b{name}\b', line):
                references[name].append(dict(file=path.name, line=i, code=line))
main = (source / 'main.asm').read_text().splitlines()
start = main.index('InputLine') + 1
end = main.index('PoseReady') + 1
after = main.index('AfterVines') + 1
wait = main.index('WaitVBlank') + 1
for name in motion:
    uses = references[name]
    assert [r['code'].split()[0] for r in uses] == ['sta', 'cmp']
    assert all(r['file'] == 'main.asm' and start < r['line'] < end for r in uses)
for name in vine[:3]:
    assert references[name] and all(r['file'] == 'vines.inc' for r in references[name])
outside = [r for r in references['V3'] if r['file'] != 'vines.inc']
assert len(outside) == 2
assert outside[0]['file'] == 'main.asm' and after < outside[0]['line'] < wait
assert outside[1]['file'] == 'raster_mid.inc' and 'V3' in outside[1]['code']

tree = ast.parse((source / 'generate.py').read_text())
ram = next(ast.literal_eval(node.value) for node in tree.body
           if isinstance(node, ast.Assign) and any(
               isinstance(t, ast.Name) and t.id == 'RAM' for t in node.targets))
removed = {'TipCol', 'TipRow', 'VineDir', 'VineRun', 'CutCell', 'VineMap'}
retained = sum(size for name, size in ram if name not in removed)
hypothetical = retained - len(motion)
stack, tips_lengths = 8, 4
assert retained == 80 and hypothetical == 76
print(json.dumps(dict(references=references, aliases=list(zip(motion, vine)),
                      without_overlay=dict(dual=retained+stack+46+tips_lengths,
                                           union=retained+stack+23+tips_lengths),
                      if_overlay_proven=dict(dual=hypothetical+stack+46+tips_lengths,
                                             union=hypothetical+stack+23+tips_lengths,
                                             union_filter=hypothetical+stack+23+tips_lengths+4),
                      status='lexical phase audit; read-before-write and runtime integration open'),
                 indent=2))
