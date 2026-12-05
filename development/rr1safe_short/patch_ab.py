from pathlib import Path
import sys
root=Path(sys.argv[1])/'src/emucore'
p=root/'System.cxx';s=p.read_text()
a='(z==0xa6||z==0xbb) && (rrDead&(z==0xa6?1:2))'
assert s.count(a)==2
s=s.replace(a,'(z==0xa6||z==0xbb||z==0xab) && (rrDead&(z==0xa6?1:z==0xbb?2:4))')
a='rrDead &= ~(z==0xa6?1:2);';assert s.count(a)==1;s=s.replace(a,'rrDead &= ~(z==0xa6?1:z==0xbb?2:4);')
p.write_text(s)
p=root/'M6502.cxx';s=p.read_text();assert s.count('rrDead=3;')==1;p.write_text(s.replace('rrDead=3;','rrDead=7;'))
