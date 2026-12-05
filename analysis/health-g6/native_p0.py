"""Reproduce the frozen G6 timing diagnostic in stock Gopher2600."""
from pathlib import Path
import subprocess,sys
g,rom,seed,out=map(lambda s:Path(s).resolve(),sys.argv[1:5])
out.mkdir(parents=True,exist_ok=True)
original=seed.read_bytes()
assert len(original)==117
for name,cool,swing,fire,door in [('original',0,0,False,1),('cool',1,0,False,1),('swing',0,1,False,1),('combined',1,1,False,1),('release',9,1,False,1),('press',9,1,True,1),('door_timers_zero',9,1,False,0)]:
    ram=bytearray(original)
    ram[0x94-128]=cool;ram[0xdd-128]=swing
    ram[0xcb-128:0xcd-128]=bytes([door,door])
    (out/f'{name}.bin').write_bytes(ram)
    commands=['PANEL SET P0PRO','PANEL RELEASE RESET','STICK LEFT DOWN']
    if fire:commands.append('STICK LEFT FIRE')
    for offset in range(0,len(ram),16):
        commands.append(f'POKE 0x{128+offset:02x} '+' '.join(str(v) for v in ram[offset:offset+16]))
    commands+=['TV','CPU','QUANTUM INSTRUCTION','ONSTEP TV,CPU','ONSTEP ON','STEP FRAME','ONSTEP OFF','TV FRAME']
    commands+=['STICK LEFT FIRE' if fire else 'STICK LEFT NOFIRE','ONSTEP ON','STEP FRAME','ONSTEP OFF','TV FRAME','STICK LEFT NOFIRE']
    commands+=['ONSTEP ON','STEP FRAME','ONSTEP OFF','TV FRAME','QUIT']
    (out/f'{name}.script').write_text('\n'.join(commands)+'\n')
    tape='PERIPHERAL LEFT STICK\n'+('STICK LEFT FIRE\n' if fire else '')+'BREAK PC 0xf020 & BANK 0\nRUN\nBREAK DROP PC 0xf020 & BANK 0\nSCRIPT '+name+'.script\n'
    (out/f'{name}.commands').write_text(tape)
    with (out/f'{name}.log').open('w') as stream:
        subprocess.run([g,'HEADLESS',rom],input=tape,text=True,cwd=out,stdout=stream,stderr=subprocess.STDOUT,check=True)
