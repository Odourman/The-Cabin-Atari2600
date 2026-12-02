"""No gameplay inputs: explicitly labelled directed fixture recording."""
import os,sys,time,csv
from pathlib import Path
log=Path(sys.argv[1]);stop=int(os.environ['CABIN_STOP_FRAME']);last=-1
with open(sys.argv[4],'w') as f:
    f.write('frame,mode\n')
    until=time.monotonic()+240
    while last<stop:
        if time.monotonic()>until:raise RuntimeError(('fixture timeout',last,stop))
        try:
            with log.open('rb') as g:
                g.seek(0,2);g.seek(max(0,g.tell()-65536));s=g.read()
            l=[z for z in s.splitlines() if z.startswith(b'CABIN_FRAME,')][-1]
            n=int(l.split(b',')[1])
            if n>last:f.write(f'{n},DIRECTED_RAM_FIXTURE\n');f.flush();last=n
        except (OSError,ValueError,IndexError):pass
        time.sleep(.015)
