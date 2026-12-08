from pathlib import Path
import itertools,sys,subprocess,os,hashlib,json
from geometry_audit import audit
D=Path(__file__).resolve().parent
a,s=map(int,sys.argv[1:]);assert 0<=a<8 and 3<=s<=6
seed=bytes.fromhex('60f0000060fc000064640000000000000100000010a30000000000a3f40f00010000e0c0e0e0e0c0e0c0e00000000000000000000f070f0f00070f070f000000010000000303031446143c000001019696000000000001000000000000010000e2f8ff1e000000000000000100008c000000000000')
assert len(seed)==117
path=D/'geometry'/f'a{a}_s{s}.bin';path.parent.mkdir(exist_ok=True)
data=bytearray()
for y,x in itertools.product(range(89),range(97)):
 v=bytearray(seed);v[0x8c-128]=x;v[0x8d-128]=y;v[0x99-128]=v[0x97-128]=a;v[0xdd-128]=s;data.extend(v)
assert len(data)==8633*117;path.write_bytes(data)
rom=D/'reference/fullgame/build/TheCabin_NTSC_F6.bin'
assert hashlib.sha256(rom.read_bytes()).hexdigest()=='743165a988654031113feb2e841dbdb96df4e1efa871d94ba0e78da119af28b6'
env=dict(os.environ,P2_LIGHT='1',P2_NO_AUDIO='1',P2_TURBO='1')
subprocess.run([sys.executable,str(D/'native_run.py'),str(rom),f'geom_a{a}_s{s}','8643','diag','-',str(path)],env=env,check=True)
q=audit(a,s);assert q and q['readbacks']==8633 and not q['errors'],q
print(json.dumps(q,indent=2))
