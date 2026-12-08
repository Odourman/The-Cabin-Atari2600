        processor 6502
        org $f574
        ldx $99
        lda $8D
        and $F339,x
        cmp $F341,x
        bne KeepAxe
        lda $8C
        sec
        sbc $F349,x
        cmp $F351,x
        bcs KeepAxe
        jmp $FAD6
KeepAxe
        jmp $F5D0
        if * > $f593
        err
        endif
        ds $f593-*,$EA
