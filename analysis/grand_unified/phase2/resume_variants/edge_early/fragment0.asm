        processor 6502
        org $faa4
        jmp $F574
        if * > $faa7
        err
        endif
        ds $faa7-*,$EA
