"""Make stills and synchronized video from genuine consecutive Stella captures."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

captures, out = map(Path, sys.argv[1:3])
out.mkdir(parents=True, exist_ok=True)
keys=('A2','Z1','Z2','Z3','Z4','Z5')
palette={'bg':'#151715','paper':'#202521','text':'#f3eddb','sub':'#c3c4b8','accent':'#e2af55'}
font_path='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=lambda pt:ImageFont.truetype(font_path,pt)
large,medium,small=font(31),font(19),font(14)
captures={k:{d:dict(np.load(captures/k/f'{d}.npz')) for d in 'LR'} for k in keys}
def paste_scaled(canvas, array, position, size):
    canvas.paste(Image.fromarray(array).resize(size,Image.Resampling.NEAREST),position)
def crop(array,x,y):
    # Baseline P1 raster starts at cabin origin (32,78). Include 4 clocks of space each side.
    return array[y+76:y+98,x+33:x+51]
labels={'A2':'Frozen reserve','Z1':'Lower head, bent trailing leg','Z2':'Toe-off, passing pose',
        'Z3':'Clear leg split, broader footfall','Z4':'Fuller arm, closer limbs','Z5':'Clear neck, separated arm'}
sheet=Image.new('RGB',(1250,1770),palette['bg'])
draw=ImageDraw.Draw(sheet)
draw.text((26,20),'THE CABIN  /  ZOMBIE WALK',font=large,fill=palette['text'])
draw.text((26,62),'STELLA   ·   Same controller inputs and frame IDs for every ROM',font=small,fill=palette['sub'])
for col,title in enumerate(('Left / stride','Left / passing','Right / stride','Right / passing')):
    draw.text((172+col*265,92),title,font=medium,fill=palette['text'])
for row,key in enumerate(keys):
    y=128+row*272
    draw.rounded_rectangle((15,y-4,1231,y+257),radius=8,fill=palette['paper'])
    draw.text((27,y+4),key,font=large,fill=palette['accent'] if key=='Z5' else palette['text'])
    left=labels[key]
    line1,_,line2=left.partition(', ')
    draw.text((27,y+45),line1,font=small,fill=palette['sub'])
    if line2:draw.text((27,y+67),line2,font=small,fill=palette['sub'])
    for col,direction in enumerate('LLRR'):
        seq=captures[key][direction]
        pose=col%2
        n=next(i for i,s in enumerate(seq['states']) if s[3]==pose)
        pixels=seq['frames'][n];x,yy=seq['states'][n][:2]
        xx=165+col*265
        paste_scaled(sheet,pixels,(xx,y+4),(250,178))
        paste_scaled(sheet,crop(pixels,x,yy),(xx+4,y+189),(106,65))
        draw.text((xx+119,y+207),'TIA detail',font=small,fill=palette['sub'])
sheet.save(out/'THE_CABIN_ZOMBIE_COMPARISON.png')

# Synchronized movement at nominal game cadence and 4x slow playback.
w,h=1036,1194
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}',
     '-r','60','-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',
     str(out/'THE_CABIN_ZOMBIE_WALK_COMPARISON.mp4')]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
length=min(len(captures[k][di]['frames']) for k in keys for di in 'LR')
for heading,repeat,loops in (('Normal speed',1,3),('4x slow motion',4,2)):
    for n in list(range(length))*loops:
        frame=Image.new('RGB',(w,h),palette['bg'])
        dr=ImageDraw.Draw(frame)
        dr.text((18,10),f'THE CABIN  /  {heading}',font=large,fill=palette['text'])
        dr.text((105,52),'WALK LEFT',font=medium,fill=palette['sub'])
        dr.text((565,52),'WALK RIGHT',font=medium,fill=palette['sub'])
        for i,k in enumerate(keys):
            y=84+i*184
            dr.text((17,y+14),k,font=medium,fill=palette['accent'] if k=='Z5' else palette['text'])
            for col,d in enumerate('LR'):
                seq=captures[k][d]
                im=seq['frames'][n]
                x,yy=seq['states'][n][:2]
                px=80+465*col
                paste_scaled(frame,im,(px,y),(238,170))
                paste_scaled(frame,crop(im,x,yy),(px+252,y+20),(144,132))
        data=frame.tobytes()
        for _ in range(repeat):
            proc.stdin.write(data)
proc.stdin.close()
assert proc.wait()==0
