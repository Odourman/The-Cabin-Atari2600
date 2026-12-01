        processor 6502
; R1 isolated real 6502 routine; no TIA, not a gameplay ROM.
; Shared 23-byte tiled occupancy, two reverse run stacks in one 32-byte pool.
; 32 run slots are a test allocation, NOT a gameplay capacity limit.
Map = $80
Runs = $97
Tip = $B7
Count = $B9
Target = $BB
Owner = $BC
N = $BD
Idx = $BE
Run = $BF
Rem = $C0
        org $F000
Entry
        jsr Cut
Stop
        brk
Cut
        ldx Target
        cpx #184
        bcs Miss
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq Miss
        jsr FindOwner
        bcc Miss
        ldy Owner
        ldx Tip,y
        jsr InitRuns
        lda N
        beq ClearRoot
ClearNext
        jsr LoadRun
        jsr ClearDispatch
        bcs CutInRun
        jsr DropRun
        jsr NextRun
        dec N
        bne ClearNext
ClearRoot
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        ldx #$ff
        jmp Finish
CutInRun
        lda Rem
        beq DropLast
        lda Run
        and #$c0
        ora Rem
        ldy Idx
        sta Runs,y
        jmp Finish
DropLast
        jsr DropRun
Finish
        ldy Owner
        txa
        sta Tip,y
        sec
        rts
Miss
        clc
        rts
DropRun
        ldy Owner
        lda Count,y
        sec
        sbc #1
        sta Count,y
        rts
FindOwner
        lda #0
        sta Owner
SearchOwner
        ldy Owner
        ldx Tip,y
        cpx #$ff
        beq NextOwner
        jsr InitRuns
        lda N
        beq SearchRoot
SearchNext
        jsr LoadRun
        jsr SearchDispatch
        bcs Found
        jsr NextRun
        dec N
        bne SearchNext
SearchRoot
        cpx Target
        beq Found
NextOwner
        inc Owner
        lda Owner
        cmp #2
        bcc SearchOwner
        clc
        rts
Found
        sec
        rts
InitRuns
        ldy Owner
        lda Count,y
        sta N
        lda Owner
        bne InitSecond
        lda N
        sec
        sbc #1
        sta Idx
        rts
InitSecond
        lda #32
        sec
        sbc N
        sta Idx
        rts
NextRun
        lda Owner
        bne NextSecond
        dec Idx
        rts
NextSecond
        inc Idx
        rts
LoadRun
        ldy Idx
        lda Runs,y
        sta Run
        and #$3f
        sta Rem
        rts
SearchDispatch
        lda Run
        cmp #$40
        bcs SearchNotRight
        jmp SearchRight
SearchNotRight
        cmp #$80
        bcs SearchNotLeft
        jmp SearchLeft
SearchNotLeft
        cmp #$c0
        bcs SearchNotDown
        jmp SearchDown
SearchNotDown
        jmp SearchUp
SearchRight
        cpx Target
        beq SearchRightFound
        lda PrevRight,x
        tax
        dec Rem
        bne SearchRight
        clc
        rts
SearchRightFound
        sec
        rts

SearchLeft
        cpx Target
        beq SearchLeftFound
        lda PrevLeft,x
        tax
        dec Rem
        bne SearchLeft
        clc
        rts
SearchLeftFound
        sec
        rts

SearchDown
        cpx Target
        beq SearchDownFound
        lda PrevDown,x
        tax
        dec Rem
        bne SearchDown
        clc
        rts
SearchDownFound
        sec
        rts

SearchUp
        cpx Target
        beq SearchUpFound
        lda PrevUp,x
        tax
        dec Rem
        bne SearchUp
        clc
        rts
SearchUpFound
        sec
        rts

ClearDispatch
        lda Run
        cmp #$40
        bcs ClearNotRight
        jmp ClearRight
ClearNotRight
        cmp #$80
        bcs ClearNotLeft
        jmp ClearLeft
ClearNotLeft
        cmp #$c0
        bcs ClearNotDown
        jmp ClearDown
ClearNotDown
        jmp ClearUp
ClearRight
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        cpx Target
        beq ClearRightFound
        lda PrevRight,x
        tax
        dec Rem
        bne ClearRight
        clc
        rts
ClearRightFound
        lda PrevRight,x
        tax
        dec Rem
        sec
        rts

ClearLeft
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        cpx Target
        beq ClearLeftFound
        lda PrevLeft,x
        tax
        dec Rem
        bne ClearLeft
        clc
        rts
ClearLeftFound
        lda PrevLeft,x
        tax
        dec Rem
        sec
        rts

ClearDown
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        cpx Target
        beq ClearDownFound
        lda PrevDown,x
        tax
        dec Rem
        bne ClearDown
        clc
        rts
ClearDownFound
        lda PrevDown,x
        tax
        dec Rem
        sec
        rts

ClearUp
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        cpx Target
        beq ClearUpFound
        lda PrevUp,x
        tax
        dec Rem
        bne ClearUp
        clc
        rts
ClearUpFound
        lda PrevUp,x
        tax
        dec Rem
        sec
        rts
        include "tables.inc"
        if * > $10000
        err
        endif
