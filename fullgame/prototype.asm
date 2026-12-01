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
        if BANK = 3
        include "game.inc"
        endif
        echo "BANK END",BANK,*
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
        org $FFA8
ToGame
        lda $FFF9
        if BANK = 3
        jmp Game
        else
        jmp $F000
        endif
        org $FFB0
ToRect
        lda $FFF7
        if BANK = 1
        jmp RectService
        else
        jmp $F000
        endif
        org $FFB8
ToCut
        lda $FFF7
        if BANK = 1
        jmp CutService
        else
        jmp $F000
        endif
        org $FFC0
ToGameReturn
        lda $FFF9
        rts
        org $FFC8
ToFrame
        lda $FFF6
        if BANK = 0
        jmp Frame
        else
        jmp $F000
        endif
        org $FFD0
ToTop
        lda $FFF8
        if BANK = 2
        jmp TopBand
        else
        jmp $F000
        endif
        org $FFD8
ToFloor
        lda $FFF6
        if BANK = 0
        jmp RowA
        else
        jmp $F000
        endif
        org $FFE0
ToBottom
        lda $FFF8
        if BANK = 2
        jmp BottomBand
        else
        jmp $F000
        endif
        org $FFE8
ToSelect
        lda $FFF9
        if BANK = 3
        jmp SelectRender
        else
        jmp $F000
        endif
        org $FFF0
ToPrep
        lda $FFF6
        if BANK = 0
        jmp PrepRows
        else
        jmp $F000
        endif
        org $FFFA
        word ToReset,ToReset,ToReset
