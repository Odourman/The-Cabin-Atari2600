import os,re
from pathlib import Path
p=Path('fullgame/game.inc');s=p.read_text()
v=int(os.environ['CABIN_SPEED'])
if v!=40:
    dx=[];dy=[]
    for slow in [False,True]:
        for n in range(16):
            x=int(not n&8)-int(not n&4);y=int(not n&2)-int(not n&1)
            m=round((181 if x and y else 256)*(v/100 if slow else 1))
            dx.append(x*m);dy.append(y*m)
    tab=[['DXLow',[x&255 for x in dx]],['DXHigh',[(x>>8)&255 for x in dx]],['DYLow',[x&255 for x in dy]],['DYHigh',[(x>>8)&255 for x in dy]]]
    s=re.sub(r'DXLow\n        byte [^\n]+\nDXHigh\n        byte [^\n]+\nDYLow\n        byte [^\n]+\nDYHigh\n        byte [^\n]+','\n'.join(n+'\n        byte '+','.join(map(str,a)) for n,a in tab),s)
    p.write_text(s)
