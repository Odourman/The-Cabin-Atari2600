#!/usr/bin/env python3
"""Lossless TIA index dump -> Stella standard NTSC RGB; nearest pixel scaling."""
from pathlib import Path
import re,json,sys
from PIL import Image
R=Path(__file__).resolve().parents[1]
palettefile=Path(sys.argv[1]);s=palettefile.read_text();s=s[s.index('const PaletteArray PaletteHandler::ourNTSCPalette = {'):];s=s[s.index('{')+1:s.index('};')];colors=[int(x,0) for x in re.findall(r'0x[0-9a-fA-F]+|\b0\b',s)];assert len(colors)==256
(R/'tools/ntsc-palette.json').write_text(json.dumps(colors)+'\n')
for scenario in ['f0-v0-middle','f0-v0-root','f1-v1-tip','f2-v0-root']:
 d=R/'evidence/stella'/scenario;cmd=next(x for x in json.loads((R/'evidence/stella/commands.json').read_text()) if x['name']==scenario);f=cmd['fire_input_frame']
 for tag,frame in [('before',f),('after',f+4)]:
  b=(d/'pixels'/f'frame-{frame:05d}.tia').read_bytes();header,pixels=b.split(b'\n',1);w,h=map(int,header.split());assert len(pixels)==w*h
  im=Image.new('RGB',(w,h));im.putdata([((colors[i]>>16)&255,(colors[i]>>8)&255,colors[i]&255) for i in pixels]);im.resize((w*4,h*2),Image.Resampling.NEAREST).save(R/'evidence'/f'{scenario}-{tag}.png')
print('Eight screenshots converted from actual Stella TIA index buffers.')
