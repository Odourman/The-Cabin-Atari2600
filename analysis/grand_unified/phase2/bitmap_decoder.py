from pathlib import Path
import subprocess,os,json,gzip,re,hashlib
D=Path(__file__).parent
poses=[];packed=[]
for i in [5,6,12]:
 s=(D/f'reference/fullgame/monster_pose{i}.inc').read_text();p=[int(x,16) for x in re.findall(r'\$([0-9A-Fa-f]{2})',s)][:16];assert len(p)==16 and all(a==b and a&0xc3==0 for a,b in zip(p[::2],p[1::2]));poses.append(p)
 n=[x>>2 for x in p[::2]];packed.extend((a<<4)|b for a,b in zip(n[::2],n[1::2]))
assert len(packed)==12
# Decoder only: X start in packed table, Y scratch index. 16 destination bytes and stack use.
body='''Decode
        ldy #0
Loop
        lda Packed,x
        pha
        and #$F0
        lsr
        lsr
        sta $80,y
        iny
        sta $80,y
        iny
        pla
        and #$0F
        asl
        asl
        sta $80,y
        iny
        sta $80,y
        iny
        inx
        cpy #16
        bne Loop
        rts
EndDecode
        org $F200
Packed
        byte '''+','.join('$%02X'%x for x in packed)+'\n'
result=[]
for j,p in enumerate(poses):
 out=D/'bitmap_probe'/str(j);out.mkdir(parents=True,exist_ok=True)
 s='''        processor 6502
        org $F000
        sei
        cld
        ldx #$FF
        txs
        lda $FFF6
        ldx #POSE
        jsr Decode
        jmp Screen
        org $F100
'''+body+'''        org $F300
Screen
        lda #2
        sta $00
        ldx #3
VS
        sta $02
        dex
        bne VS
        lda #0
        sta $00
        ldx #0
Lines
        sta $02
        inx
        bne Lines
        sta $02
        sta $02
        sta $02
        jmp Screen
        org $FFFA
        word $F000,$F000,$F000
'''
 (out/'probe.asm').write_text(s);subprocess.run(['/mnt/data/phase2/kit/kit/bin/dasm','probe.asm',f'-DPOSE={j*4}','-f3','-obank.bin','-lbank.lst','-sbank.sym'],cwd=out,check=True,stdout=subprocess.DEVNULL);rom=(out/'bank.bin').read_bytes()*4;assert len(rom)==16384;(out/'probe.bin').write_bytes(rom)
 env=dict(os.environ,P2_BUS_ALL='1',P2_OBSERVER=str(D/'observer2/stella-observer'));subprocess.run(['python',str(D/'native_run.py'),str(out/'probe.bin'),f'bitmap{j}','4','normal','-'],env=env,check=True)
 sym={a:int(b,16) for a,b in re.findall(r'^(\w+)\s+([0-9A-Fa-f]+)',(out/'bank.sym').read_text(),re.M)};ram=[];start=None;end=None
 for l in gzip.open(D/'runs'/f'bitmap{j}'/'tia.log.gz','rt'):
  q=l.strip().split(',')
  if q[0]=='P2_BUS_R':
   if int(q[4],16)==sym['Decode'] and start is None:start=int(q[2]);
   if int(q[4],16)==sym['EndDecode']-1 and int(q[1])-int(q[2])==6 and start is not None and end is None:end=int(q[1])
  if q[0]=='CABIN_FRAME':ram.append(bytes.fromhex(q[3])[:16]);
 assert ram[-1]==bytes(p),(j,ram[-1],p)
 assert start is not None and end is not None
 result.append({'pose':[5,6,12][j],'output':list(ram[-1]),'bytes':sym['EndDecode']-sym['Decode'],'cycles_including_rts':end-start,'ram':16,'stack_peak_including_jsr':3,'sha':hashlib.sha256(rom).hexdigest()})
(D/'bitmap_decoder.json').write_text(json.dumps({'packed':packed,'original_bytes':48,'packed_bytes':12,'cases':result},indent=2));print(result)
