        processor 6502
        include "ram.inc"
        if BANK = 0
        include "render.inc"
        endif
        if BANK = 1
        include "logic.inc"
        endif
        if BANK = 2
        include "pair.inc"
        endif
        if BANK > 2
        org $F000
UnusedBank
        jmp ToReset
        endif
        if * > $FF80
        err
        endif
        org $FF80
ToLogic
        lda $FFF7
        if BANK = 1
        jmp Logic
        else
        jmp $F000
        endif
        org $FF88
ToRender
        lda $FFF6
        if BANK = 0
        jmp AfterLogic
        else
        jmp $F000
        endif
        org $FF90
ToReset
        lda $FFF6
        jmp $F000
        org $FF98
ToPair
        lda $FFF8
        if BANK = 2
        jmp PairCheck
        else
        jmp $F000
        endif
        org $FFA0
ToPairReturn
        lda $FFF7
        if BANK = 1
        jmp PairReturn
        else
        jmp $F000
        endif
        org $FFFA
        word ToReset,ToReset,ToReset
