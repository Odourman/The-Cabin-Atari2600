from pathlib import Path
import sys,json
root=Path(sys.argv[1])
def load(name):
 f={};p={}
 for line in (root/(name+'.log')).read_text().splitlines():
  v=line.split(',')
  if v[0]=='PACHINKO_FRAME':f[int(v[1])]=v[2:]
  elif v[0]=='PACHINKO_POP_FRAME':p[int(v[1])]=v[2:]
 assert len(f)==len(p)==700,name
 return f,p
base,bp=load('old');result={}
for name in ('hstrip','p1','control','p1-control','p2-final'):
 f,p=load(name)
 changed=[n for n in range(1,701) if base[n][1:]!=f[n][1:] or bp[n]!=p[n]]
 result[name]={'f648_651':{n:f[n] for n in range(648,652)},'world_mismatches_excluding_scanline':changed,'not_262_frames_2_700':{n:f[n][0] for n in range(2,701) if int(f[n][0])!=262}}
print(json.dumps(result,indent=2))
