from pathlib import Path
import sys,hashlib,json
a,b=map(lambda p:Path(p).read_bytes(),sys.argv[1:3])
assert hashlib.sha256(a).hexdigest()=='b25a51763ea327c283b86261545b18e341b179a0b59087a3da99924a2249a99d'
assert len(a)==len(b)==16384
cfg=json.loads(Path('fullgame/monster_size.json').read_text());want=bytearray(a)
for off,p in zip([0x6c3,0x727],cfg['poses']):want[off:off+16]=bytes(x for v in p for x in (v,v))
assert bytes(want)==b
diff=[i for i in range(len(a)) if a[i]!=b[i]]
assert diff and all(0x6c3<=i<0x6d3 or 0x727<=i<0x737 for i in diff)
print(json.dumps(dict(sha256=hashlib.sha256(b).hexdigest(),changed_bytes=len(diff),offsets=[hex(i) for i in diff],banks1_2_3_identical=True),indent=2))
