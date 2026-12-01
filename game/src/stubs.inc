; F6 bank-switch stubs, identical addresses in all four banks.
; The hotspot read switches bank; the jmp is fetched from the new bank.
        org $FF80
ToB0Reset
        lda $FFF6
        ifconst Reset
        jmp Reset
        else
        jmp $F000
        endif
        org $FF88
ToB0Overscan
        lda $FFF6
        ifconst AfterRender
        jmp AfterRender
        else
        jmp $F000
        endif
        org $FF90
ToB2Top
        lda $FFF8
        ifconst TopKernel
        jmp TopKernel
        else
        jmp $F000
        endif
        org $FF98
ToB2Bottom
        lda $FFF8
        ifconst BottomKernel
        jmp BottomKernel
        else
        jmp $F000
        endif
        org $FFA0
ToB1Mid
        lda $FFF7
        ifconst MidKernel
        jmp MidKernel
        else
        jmp $F000
        endif
        org $FFA8
ToB3Mid
        lda $FFF9
        ifconst MidKernel
        jmp MidKernel
        else
        jmp $F000
        endif
        org $FFB0
ToB2Vines
        lda $FFF8
        ifconst VineLogic
        jmp VineLogic
        else
        jmp $F000
        endif
        org $FFB8
ToB0Vines
        lda $FFF6
        ifconst AfterVines
        jmp AfterVines
        else
        jmp $F000
        endif
        org $FFC0
ToB0Cut
        lda $FFF6
        ifconst CutBank0
        jmp CutBank0
        else
        jmp $F000
        endif
        org $FFC8
ToB2CutReturn
        lda $FFF8
        ifconst CutReturn
        jmp CutReturn
        else
        jmp $F000
        endif
        org $FFD0
ToB0Grow
        lda $FFF6
        ifconst GrowBank0
        jmp GrowBank0
        else
        jmp $F000
        endif
        org $FFD8
ToB2GrowReturn
        lda $FFF8
        ifconst GrowReturn
        jmp GrowReturn
        else
        jmp $F000
        endif
        org $FFFA
        word ToB0Reset,ToB0Reset,ToB0Reset
