from pathlib import Path
import re, json, zipfile, hashlib
D=Path(__file__).parent.resolve()
root=D.parent
a=(D/'base/build/TheCabin_NTSC_F6.bin').read_bytes(); b=(D/'integrated/build/TheCabin_NTSC_F6.bin').read_bytes()
assert len(a)==len(b)==16384
changed=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
assert all(i<4096 and (0x92<=i<=0xf7 or 0x970<=i<=0x9d7 or 0xc96<=i<=0xcf9) for i in changed)
assert a[0xfd7c-0xf000+3*4096:0xfea5-0xf000+3*4096]==b[0xfd7c-0xf000+3*4096:0xfea5-0xf000+3*4096]==bytes([0xea])*297
assert a[0x96e:0x970]==b[0x96e:0x970]
assert b[0xe1:0xf8]==bytes([0xea])*23, b[0xe1:0xf8].hex()
assert b[0x970:0x9d4]==bytes(i%10 for i in range(100))
assert b[0xc96:0xcfa]==bytes(i//10 for i in range(100))
assert b[0x9d4:0x9d8]==bytes([2,18,34,50])
source_diffs=[]
for p in (D/'base').iterdir():
    if p.is_file() and p.read_bytes()!=(D/'integrated'/p.name).read_bytes():source_diffs.append(p.name)
assert sorted(source_diffs)==['clock_bcd.inc','render.inc']
common=0; differences=[]
for bank in range(4):
    def syms(arm):
        return {k:int(v,16) for k,v in re.findall(r'^(\w+)\s+([0-9a-fA-F]+)',(D/arm/f'build/bank{bank}.sym').read_text(),re.M)}
    x,y=syms('base'),syms('integrated'); common+=len(x.keys()&y.keys())
    differences += [(bank,k,x[k],y[k]) for k in x.keys()&y.keys() if x[k]!=y[k]]
assert not differences,differences
with zipfile.ZipFile(root/'inputs/core.zip') as z:
    names=[x.filename for x in z.infolist() if not x.is_dir()]
    manifest=z.read('MANIFEST.sha256').decode().splitlines()
    listed=[line.split(maxsplit=1)[1].lstrip('*').removeprefix('./') for line in manifest]
    assert len(set(names))==len(names)
    assert set(names)-set(listed)=={'MANIFEST.sha256'},set(names)-set(listed)
    assert set(listed)<=set(names)
    assert z.testzip() is None
report=dict(rom_sha256=hashlib.sha256(b).hexdigest(),bank_diffs=[sum(4096*k<=i<4096*(k+1) for i in changed) for k in range(4)],reserve_bytes=297,source_diffs=source_diffs,common_symbols=common,changed_common_symbols=differences,exact_table_entries=204,pad=23,manifest=len(manifest),zip_members=len(names),changed_offsets=[hex(i) for i in changed])
(root/'evidence/static.json').write_text(json.dumps(report,indent=2)); print(json.dumps({k:v for k,v in report.items() if k!='changed_offsets'},indent=2))
