        processor 6502
        org $f3f5
        jmp $F457
        if * > $f3fc
        err
        endif
        ds $f3fc-*,$EA
