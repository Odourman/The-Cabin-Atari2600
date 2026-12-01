import os,re
from pathlib import Path
p=Path('fullgame/game.inc');s=p.read_text()
v=os.environ['CABIN_PRESSURE']
if v!='base':
    nopen,nclosed,eopen,eclosed,bonus={'moderate':(8,20,6,14,14),'strong':(6,14,4,12,10)}[v]
    a=s.index('\nSetDoorWait\n');b=s.index('\n; Reused TIA effects',a)
    t=s[a:b].replace('adc #12','adc #'+str(nopen)).replace('adc #34','adc #'+str(nclosed)).replace('adc #8','adc #'+str(eopen),1 if nopen!=8 else 0)
    # Construct exact table change without accidental chained substitutions.
    t=s[a:b]
    for old,new in [(12,nopen),(34,nclosed),(8,eopen),(26,eclosed)]:
        t=re.sub(r'adc #'+str(old)+r'(?=\n)',lambda m,n=new:'adc #'+str(n),t,count=1) if old!=8 else t
    # Match exact labels rather than searching newly changed values.
    t=s[a:b].replace('adc #12\n','adc #NOPEN\n').replace('adc #34\n','adc #NCLOSED\n').replace('adc #8\n','adc #EOPEN\n').replace('adc #26\n','adc #ECLOSED\n')
    for k,n in [('NOPEN',nopen),('NCLOSED',nclosed),('EOPEN',eopen),('ECLOSED',eclosed)]:t=t.replace(k,str(n))
    s=s[:a]+t+s[b:];s=s.replace('adc #28\n        bcc BonusOK','adc #'+str(bonus)+'\n        bcc BonusOK')
    p.write_text(s)
