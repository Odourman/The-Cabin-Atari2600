        processor 6502
        org $f339
        byte $FF,$FF,$FF,$FF,$FE,$FE,$FF,$FE
        byte $FF,$FF,$FF,1,30,40,$FF,40
        byte 0,0,0,0,94,93,0,0
        byte 0,0,0,97,1,2,0,1
        if * > $f359
        err
        endif
        ds $f359-*,$EA
