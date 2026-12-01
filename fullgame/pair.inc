        org $F000
PairCheck
        lda Base
        lsr
        sta Tmp
        lda Base+1
        lsr
        lsr
        lsr
        lsr
        and #7
        ora Tmp
        tax
        lda PairLo,x
        sta Ptr
        lda PairHi,x
        sta Ptr+1
        ldy Length
        lda (Ptr),y
        cmp Length+1
        jmp ToPairReturn
        include "pair_data.inc"
PairEnd

        include "bands.inc"
