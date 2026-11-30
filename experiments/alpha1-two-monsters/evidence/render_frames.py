"""Approximate TIA renderer driven by the py65 whole-ROM simulation in frame_timing.py.
Draws PF, P0, P1 and M0 from the actual register writes and their CPU cycles.
Developer visual aid only: object positions may be off by a few pixels, colours are approximate,
and it is not Stella or hardware output."""
from pathlib import Path
import sys
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parent))
import frame_timing as ft

RGB={0x00:(0,0,0),0x0C:(170,170,170),0x22:(134,61,11),0x24:(153,87,24),0x2A:(205,155,62),0x1E:(252,252,104),
     0x66:(184,70,162),0x46:(200,72,72),0xC6:(61,151,60),0xCE:(134,253,133)}
def rgb(c):return RGB.get(c&0xFE,(128,128,128))

def capture(setup,frames,input_fn=None):
 events=[]
 m_lines=[]
 def on_write(t,reg,v):events.append((t,reg,v))
 orig=ft.Machine.__init__
 holder={}
 def init(s):orig(s);holder['m']=s
 ft.Machine.__init__=init
 try:ft.run(setup,frames=frames,input_fn=input_fn,on_write=on_write)
 finally:ft.Machine.__init__=orig
 return events,holder['m'].vsync_lines

def render(events,start_line,end_line):
 st={r:0 for r in range(0x40)};pos={0x10:3,0x11:3,0x12:2}
 img=Image.new('RGB',(160,192));vis=None;row=0
 i=0;n=len(events)
 while i<n and events[i][0]<start_line*76:
  t,reg,v=events[i];st[reg]=v
  if reg in pos:pos[reg]=objpos(t,reg)
  if reg==0x2A:hmove(st,pos)
  i+=1
 for line in range(start_line,end_line):
  base=line*228
  for x in range(-68,160):
   clock=base+68+x
   while i<n and 3*(events[i][0]+1)<=clock:
    t,reg,v=events[i];st[reg]=v
    if reg in pos:pos[reg]=objpos(t,reg)
    if reg==0x2A:hmove(st,pos)
    if reg==0x01 and not v&2 and vis is None:vis=line
    i+=1
   if x<0 or vis is None or st[0x01]&2 or row>=192:continue
   img.putpixel((x,row),pixel(st,pos,x))
  if vis is not None and not st[0x01]&2 and row<192:row+=1
 return img

def objpos(t,reg):
 p=3*((t+1)%76)-68
 if p<0:return 3 if reg!=0x12 else 2
 return (p+(5 if reg!=0x12 else 4))%160

def hmove(st,pos):
 for r,hm in ((0x10,0x20),(0x11,0x21),(0x12,0x22)):
  d=st[hm]>>4
  if d>7:d-=16
  pos[r]=(pos[r]-d)%160

def pfbit(st,x):
 half=x//80;cell=(x%80)//4
 if cell<4:return st[0x0D]>>(4+cell)&1
 if cell<12:return st[0x0E]>>(11-cell)&1
 return st[0x0F]>>(cell-12)&1

def player(grp,ref,p,x):
 d=(x-p)%160
 if d>=8:return 0
 return grp>>(d if ref&8 else 7-d)&1

def pixel(st,pos,x):
 if player(st[0x1B],st[0x0B],pos[0x10],x):return rgb(st[0x06])
 if st[0x1D]&2 and (x-pos[0x12])%160<(1<<((st[0x04]>>4)&3)):return rgb(st[0x06])
 if player(st[0x1C],st[0x0C],pos[0x11],x):return rgb(st[0x07])
 if pfbit(st,x):return rgb(st[0x08])
 return rgb(st[0x09])

def blend(a,b):return Image.blend(a,b,0.5)

def shot(setup,frames,input_fn=None):
 events,vs=capture(setup,frames,input_fn)
 a=render(events,vs[-3],vs[-2]);b=render(events,vs[-2],vs[-1])
 return blend(a,b)

if __name__=='__main__':
 A=ft.syms;ram=ft.ram;many=ft.many
 def hold(mask):
  def f(m,n):m.swcha=mask
  return f
 T=A['Tick'];PX=A['PlayerX'];PY=A['PlayerY']
 def fire_right(m,n):m.swcha=0x7F;m.fire=0
 scenes=[
  ('Start: doors closed, clock running',many(ram(A['MinBin'],2),ram(A['SecBin'],34)),8,None),
  ('Left timer expires: door opens, monster enters',many(ram(A['DoorTimer'],1),ram(T,15)),8,None),
  ('Both doors open, two monsters chase',many(ram(A['DoorTimer'],1),ram(A['DoorTimer']+1,1),ram(T,15)),90,None),
  ('Girl swings the axe to the right',many(),4,fire_right),
  ('Girl walks into open right door: it closes',many(ram(A['DoorOpen']+1,1),ram(PX,112),ram(PY,90)),40,lambda m,n:setattr(m,'swcha',0x7F)),
  ('Monster contact: collapse, time frozen',many(ram(A['HP'],1),ram(A['MonsterX'],84),ram(A['MonsterY'],90),ram(A['SecBin'],17)),30,None),
 ]
 out=Path(__file__).resolve().parent
 tiles=[]
 for k,(title,setup,frames,inp) in enumerate(scenes):
  img=shot(setup,frames,inp).resize((480,384),Image.NEAREST)
  img.save(out/f'door-scene-{k}.png')
  tile=Image.new('RGB',(480,412),(24,24,24));tile.paste(img,(0,28))
  ImageDraw.Draw(tile).text((8,8),title,fill=(255,255,255))
  tiles.append(tile)
 sheet=Image.new('RGB',(960,412*((len(tiles)+1)//2)),(24,24,24))
 for k,t in enumerate(tiles):sheet.paste(t,((k%2)*480,(k//2)*412))
 sheet.save(out/'door-scenes.png');print('wrote',out/'door-scenes.png')
