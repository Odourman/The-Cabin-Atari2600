#!/usr/bin/env python3
"""Stock-Stella visual regression: black-window root width survives GAME RESET.

Compares two green central M1 anchors in actual game screenshots before,
during and after holding F2. Visual evidence, NOT whole-frame TIA timing.
"""
from PIL import Image
from pathlib import Path
import sys,json
folder=Path(sys.argv[1])
frames=("start","reset_held","reset")
ims={name:Image.open(folder/f"{name}.png").convert("RGB") for name in frames}
assert len({im.size for im in ims.values()})==1
w,h=ims["start"].size
assert w>=600 and h>=600,(w,h)
res={}
for name,im in ims.items():
    res[name]=[]
    for fy in (0.1944,0.73):
        y=round(h*fy);x0=w*2//5;x1=w*3//5
        mask=[]
        for x in range(x0,x1):
            r,g,b=im.getpixel((x,y))
            mask.append(g>r+30 and g>b+30)
        runs=[];start=None
        for i,on in enumerate(mask+[False]):
            if on and start is None:start=i
            if not on and start is not None:
                runs.append([x0+start,x0+i-1]);start=None
        assert runs,(name,y)
        chosen=min(runs,key=lambda run:abs((run[0]+run[1])/2-w/2))
        res[name].append({"y":y,"x0":chosen[0],"x1":chosen[1],
                          "width_px":chosen[1]-chosen[0]+1})
for i in range(2):
    width=res["start"][i]["width_px"]
    assert width>=12,("root too thin at start",i,width)
    for frame in ("reset_held","reset"):
        assert res[frame][i]["width_px"]==width,("M1 width lost after F2",i,frame,res)
print(json.dumps({"result":"VISUAL_PASS","black_window_root_pixel_runs":res,
"scope":"stock Stella 6.7.1 screenshots, both roots, before/during/after F2"},indent=2))
