import os,re
from pathlib import Path
factor=int(os.environ['CABIN_GROWTH'])
p=Path('fullgame/logic.inc');s=p.read_text()
a=[n//factor for n in range(48,64)]
s=re.sub(r'GrowthDelay\n        byte [^\n]+','GrowthDelay\n        byte '+','.join(map(str,a)),s)
s=s.replace('cmp #6\n        bcs RankHitDone\n        lda #6',f'cmp #{max(4,18//factor)}\n        bcs RankHitDone\n        lda #{max(4,18//factor)}')
s=s.replace('lda #7\n        sta Timer,x\n        rts\nGrowthDelay',f'lda #{max(5,20//factor)}\n        sta Timer,x\n        rts\nGrowthDelay')
p.write_text(s)
p=Path('fullgame/game.inc');s=p.read_text().replace('lda #20\n        sta Timer\n        lda #24',f'lda #{60//factor}\n        sta Timer\n        lda #{(70+factor-1)//factor}')
p.write_text(s)
