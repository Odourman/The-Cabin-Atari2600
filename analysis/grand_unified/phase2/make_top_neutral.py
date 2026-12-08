from pathlib import Path
import subprocess,hashlib,json
D=Path(__file__).parent;R=(D/'reference/fullgame/build/TheCabin_NTSC_F6.bin').read_bytes();p=D/'resume_variants/top_neutral';p.mkdir(exist_ok=True)
s='''        processor 6502
        org $F5D7
        bne NewValid
        jmp $FAD6
EmptyTop
        jmp $FAD6
        ds $F5E3-*,$EA
NewValid
        lda $A3
        cmp #249
        beq EmptyTop
        nop
        lda $A2
        if * != $F5EC
        err
        endif
''';(p/'fragment.asm').write_text(s)
subprocess.run(['/mnt/data/phase2/kit/kit/bin/dasm','fragment.asm','-f3','-ofragment.bin','-lfragment.lst','-sfragment.sym'],cwd=p,check=True);b=(p/'fragment.bin').read_bytes();assert len(b)==0xf5ec-0xf5d7
r=bytearray(R);off=3*4096+0x5d7;r[off:off+len(b)]=b;(p/'diagnostic.bin').write_bytes(r);(p/'identity.json').write_text(json.dumps({'sha':hashlib.sha256(r).hexdigest(),'changed':sum(x!=y for x,y in zip(R,r)),'region':['F5D7','F5EB']},indent=2));print((p/'identity.json').read_text())
