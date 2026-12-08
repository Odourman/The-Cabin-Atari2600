import json,pathlib
root=pathlib.Path(__file__).parent
c=json.loads((root.parent/'restore/fullgame/catalog.json').read_text()); paths=c['paths']; spans=c['spans']; codes={tuple(s):i for i,s in enumerate(spans)}
def emit(n,a):return n+'\n'+''.join('        byte '+','.join(map(str,a[i:i+16]))+'\n' for i in range(0,len(a),16))
def masks(s):
 lo,hi=s; b=[0]*40
 if lo>=0:
  for x in range(lo,hi+1):b[x+7]=1
 return [sum(b[4+i]<<(7-i) for i in range(8)),sum(b[12+i]<<i for i in range(8)),sum(b[20+i]<<(4+i) for i in range(4)),sum(b[24+i]<<(7-i) for i in range(8))]
prefix=[];off=[]
for p in paths:
 off.append(len(prefix))
 for k,(x,y) in enumerate(p):
  xs=[a for a,b in p[:k+1] if b==y];prefix.append(codes[min(xs),max(xs)])
s=emit('FullRows',c['full'])+emit('Entries',c['entry'])+emit('PathLength',c['lengths'])+emit('PrefixLo',['<(PrefixData+'+str(x)+')' for x in off])+emit('PrefixHi',['>(PrefixData+'+str(x)+')' for x in off])+emit('PrefixData',prefix)
for i in range(4):s+=emit('Mask'+str(i),[masks(q)[i] for q in spans])
(root/'tables.inc').write_text(s)
# Actual H1 art, fixed diagnostic anchors; page-safe y indexing.
art=[[56,60,60,24,60,90,90,24,60,126,36,36],[12,12,12,12,16,16,60,60,48,48,56,56,36,36,36,36],[12,12,12,12,16,16,60,60,48,48,16,16,16,16,24,24],[7,7,255,255,255,255,7,7]]
s='        align 256\n'
for name,y,a in zip(['GirlData','Mon0Data','Mon1Data','AxeData'],[44,35,45,46],art):
 s+=emit(name,[0]*y+a+[0]*(105-y-len(a)))
 s+='        align 128\n'
(root/'art.inc').write_text(s)
