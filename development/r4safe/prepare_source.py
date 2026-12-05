from pathlib import Path
import tarfile,hashlib,sys
D=Path(sys.argv[2]);D.mkdir(parents=True,exist_ok=True)
src=Path(sys.argv[1]);assert hashlib.sha256(src.read_bytes()).hexdigest()=="5d2f37329bbd46b5c72e910ddb5abf4d74aa902075eec08571c1548cb2da3ce8"
with tarfile.open(src) as t:t.extractall(D,filter='data')
p=D/'fullgame/logic.inc';s=p.read_text();i=s.index('\nRectService\n');j=s.index('\nCutService\n',i)
f=Path(__file__).with_name('r4_safe.asm').read_text();f=f[f.index('\nRectService\n'):]
p.write_text(s[:i]+f+'        ; R4-safe: keep following routines and data fixed.\n        ds $F0D8-*,$EA\n'+s[j:])
