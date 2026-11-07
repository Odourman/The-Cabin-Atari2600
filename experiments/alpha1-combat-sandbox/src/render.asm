        processor 6502
GirlPtr = $87
ObjectPtr = $98
RenderMode = $A1
        org $F000
RenderStart
        include "raster.inc"
        jmp $FF90
        include "renderdata.inc"
CodeEnd
        if * > $FF80
        err
        endif
        org $FF80
        lda $FFF9
        jmp $F000
        org $FF90
        lda $FFF8
        jmp $F800
        org $FFA0
        lda $FFF8
        jmp $F000
        org $FFFA
        word $FFA0,$FFA0,$FFA0
