from pathlib import Path
import re, json, statistics
w=Path.cwd()
g=w/'runs/rebalance/game.inc';p=w/'runs/rebalance/result.inc'
s=(w/'inputs/core/source/game.inc').read_text()
a=s.index('\nPressureTable\n')
b=s.index('\nPRowOffset\n',a)
old=[int(x,16) for x in re.findall(r'\$([a-f0-9]{2})',s[a:b])]
assert len(old)==42
assert min(1+(n&15) for n in old)==2
# Expert uses the available 32-frame quantization and unchanged single draw
# Rand & mask. All seven rows are nonincreasing for every possible Rand.
wanted=[[(8,11),(7,11),(6,11),(6,3),(6,2),(5,3),(4,3)],
        [(2,1),(2,1),(2,1),(2,0),(2,0),(2,0),(2,0)],
        [(2,0),(2,0),(2,0),(2,0),(2,0),(2,0),(2,0)]]
new=old[21:]+[(m<<4)|(minv-1) for row in wanted for minv,m in row]
def wait(v,r): return 1+(v&15)+(r&(v>>4))
for a1 in range(3):
 assert all(wait(new[21+7*a1+i],r)>=wait(new[22+7*a1+i],r) for i in range(6) for r in range(256))
 assert all(wait(new[21+7*a1+i],r)<=wait(new[7*a1+i],r) for i in range(7) for r in range(256))
txt='\nPressureTable\n'+''.join('        byte '+','.join(f'${n:02x}' for n in new[i:i+7])+'\n' for i in range(0,42,7))
s=s[:a]+txt.rstrip('\n')+s[b:]
assert s.count('C1SpeedMode\n        bit.w RunMode')==1
s=s.replace('C1SpeedMode\n        bit.w RunMode','C1SpeedMode\n        ; Both live modes use the prior Expert speed path, including cycles.\n        bit.w PlantMask')
g.write_text(s)
q=(w/'inputs/core/source/result.inc').read_text()
for k,x,y in [('PFirst','6,4','4,3'),('PMask','7,3','3,3'),('PSecond','15,11','11,8')]:
 assert f'{k}\n        byte {x}' in q
 q=q.replace(f'{k}\n        byte {x}',f'{k}\n        byte {y}')
p.write_text(q)
def info(v):return [wait(v,0),wait(v,255),statistics.mean(wait(v,r) for r in range(256)),f'${v:02x}']
rows=[dict(class_name=('killed door closed','one open','both open')[j//7],min0_6plus=j%7,old_Classic=info(old[j]),old_Expert=info(old[j+21]),new_Classic=info(new[j]),new_Expert=info(new[j+21]),reduction_pct=round(100*(1-info(new[j+21])[2]/info(old[j+21])[2]),5)) for j in range(21)]
(w/'evidence/tables.json').write_text(json.dumps(rows,indent=2))
l=w/'inputs/core/source/logic.inc';s=l.read_text()
assert s.count('RegrowNormal\n        lda #56\n')==1
(w/'runs/rebalance/logic.inc').write_text(s.replace('RegrowNormal\n        lda #56\n','RegrowNormal\n        lda #84                ; both modes inherit prior Expert regrowth\n'))
# Keep the timed old Expert kill path in both new modes. For each of
# the three door classes a taken zero-offset BVC costs Classic one extra CPU
# cycle, offsetting the one-cycle shorter Classic prefix (Y stays 0 vs 3).
g=w/'runs/rebalance/game.inc'
s=g.read_text()
a=s.index('\n        ; Three explicitly modeled entries into a legal NMOS instruction')
b=s.index('\n        ds $F47C-*,$EA',a)
s=s[:a]+"""
        ; Same timings as the previous Expert lane. A taken zero-offset
        ; branch pays Classic's one-cycle shorter row setup, no writes.
PhaseClosed
        bvc PhaseClosedBalanced
PhaseClosedBalanced
        nop
        jmp PhaseSave"""+s[b:]
s=s.replace('bvc PhaseClassicBoth','bvc PhaseSave').replace('bvc PhaseClassicOne\n        nop','bvc PhaseOneBalanced\nPhaseOneBalanced\n        nop')
g.write_text(s)
