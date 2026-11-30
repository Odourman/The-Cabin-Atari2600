        processor 6502
; R2: endpoint-coded runs, exclusive segment limits, exact grouped masks.
; 32 run slots remain a diagnostic allocation, not a gameplay limit.
Map = $80
Runs = $97
Tip = $B7
Count = $B9
Target = $BB
Owner = $BC
N = $BD
Idx = $BE
Start = $BF
EndCell = $C0
CutIdx = $C1
CutPrev = $C2
TCol = $C3
TRow = $C4
Limit = $C5
LimitByte = $C6
KeepMask = $C7
Other = $C8
        org $F000
Entry
        jsr Cut
Stop
        brk
Cut
        ldx Target
        cpx #184
        bcs EarlyMiss
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq EarlyMiss
        cpx #0
        beq RootA
        cpx #183
        beq RootB
        lda CellCol,x
        sta TCol
        lda CellRow,x
        sta TRow
        jsr FindOwner
        bcs Prepare
EarlyMiss
        clc
        rts
RootA
        lda #0
        jmp RootSetup
RootB
        lda #1
RootSetup
        sta Owner
        eor #1
        sta Other
        tay
        lda #$ff
        sta CutIdx
        lda Count,y
        bne Prepare
        ; Other path empty or root-only: clear 23 bytes, restore its root.
        ldy #22
        lda #0
RootClearLoop
        sta Map,y
        dey
        bpl RootClearLoop
        ldy Other
        ldx Tip,y
        cpx #$ff
        beq RootFinish
        ldy ByteIndex,x
        lda CellMask,x
        sta Map,y
RootFinish
        ldy Owner
        lda #0
        sta Count,y
        ldx #$ff
        jmp Finish
Prepare
        ldy Owner
        ldx Tip,y
        jsr InitRuns
        lda N
        beq ClearRoot
ClearNext
        jsr GetStart
        lda Idx
        cmp CutIdx
        bne FullSegment
        lda CutPrev
        jmp SetLimit
FullSegment
        lda Start
SetLimit
        sta Limit
        jsr ClearDispatch
        lda Idx
        cmp CutIdx
        beq PartialFinish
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
PartialFinish
        cpx Start
        beq DropLast
        txa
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
        beq SearchOther
        jsr InitRuns
        lda N
        beq SearchOther
SearchNext
        jsr GetStart
        lda N
        and #1
        bne SearchVertical
        lda CellRow,x
        cmp TRow
        bne NoMatch
        jmp SearchRange
SearchVertical
        lda CellCol,x
        cmp TCol
        bne NoMatch
SearchRange
        lda Start
        cmp EndCell
        bcc SearchAscending
        lda Target
        cmp EndCell
        bcc NoMatch
        cmp Start
        bcc Found
        jmp NoMatch
SearchAscending
        lda Target
        cmp Start
        bcc NoMatch
        beq NoMatch
        cmp EndCell
        bcc Found
        beq Found
NoMatch
        ldx Start
        jsr NextRun
        dec N
        bne SearchNext
SearchOther
        inc Owner
        lda Owner
        cmp #2
        bcc SearchOwner
        clc
        rts
Found
        lda Idx
        sta CutIdx
        ldx Target
        lda N
        and #1
        bne FoundVertical
        lda Start
        cmp EndCell
        bcc FoundRight
        inx
        jmp SavePrevX
FoundRight
        dex
SavePrevX
        stx CutPrev
        sec
        rts
FoundVertical
        lda Start
        cmp EndCell
        bcc FoundDown
        lda PrevUp,x
        jmp SavePrev
FoundDown
        lda PrevDown,x
SavePrev
        sta CutPrev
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
GetStart
        stx EndCell
        lda N
        cmp #1
        beq GetRoot
        ldy Idx
        lda Owner
        bne StartSecond
        dey
        jmp ReadStart
StartSecond
        iny
ReadStart
        lda Runs,y
        sta Start
        rts
GetRoot
        lda Owner
        beq RootZero
        lda #183
RootZero
        sta Start
        rts
ClearDispatch
        lda N
        and #1
        bne DispatchVertical
        lda Start
        cmp EndCell
        bcs DispatchLeft
        jmp ClearRight
DispatchLeft
        jmp ClearLeft
DispatchVertical
        lda Start
        cmp EndCell
        bcs DispatchUp
        jmp ClearDown
DispatchUp
        jmp ClearUp
ClearRight
        ldy Limit
        lda ChunkMaskRight,y
        eor #$ff
        sta KeepMask
        lda ByteIndex,y
        sta LimitByte
LoopRight
        cpx Limit
        beq DoneRight
        ldy ByteIndex,x
        cpy LimitByte
        beq PartialRight
        lda Map,y
        and ChunkMaskRight,x
        sta Map,y
        lda NextRight,x
        tax
        jmp LoopRight
PartialRight
        lda ChunkMaskRight,x
        ora KeepMask
        and Map,y
        sta Map,y
        ldx Limit
DoneRight
        rts

ClearLeft
        ldy Limit
        lda ChunkMaskLeft,y
        eor #$ff
        sta KeepMask
        lda ByteIndex,y
        sta LimitByte
LoopLeft
        cpx Limit
        beq DoneLeft
        ldy ByteIndex,x
        cpy LimitByte
        beq PartialLeft
        lda Map,y
        and ChunkMaskLeft,x
        sta Map,y
        lda NextLeft,x
        tax
        jmp LoopLeft
PartialLeft
        lda ChunkMaskLeft,x
        ora KeepMask
        and Map,y
        sta Map,y
        ldx Limit
DoneLeft
        rts

ClearDown
        ldy Limit
        lda ChunkMaskDown,y
        eor #$ff
        sta KeepMask
        lda ByteIndex,y
        sta LimitByte
LoopDown
        cpx Limit
        beq DoneDown
        ldy ByteIndex,x
        cpy LimitByte
        beq PartialDown
        lda Map,y
        and ChunkMaskDown,x
        sta Map,y
        lda NextDown,x
        tax
        jmp LoopDown
PartialDown
        lda ChunkMaskDown,x
        ora KeepMask
        and Map,y
        sta Map,y
        ldx Limit
DoneDown
        rts

ClearUp
        ldy Limit
        lda ChunkMaskUp,y
        eor #$ff
        sta KeepMask
        lda ByteIndex,y
        sta LimitByte
LoopUp
        cpx Limit
        beq DoneUp
        ldy ByteIndex,x
        cpy LimitByte
        beq PartialUp
        lda Map,y
        and ChunkMaskUp,x
        sta Map,y
        lda NextUp,x
        tax
        jmp LoopUp
PartialUp
        lda ChunkMaskUp,x
        ora KeepMask
        and Map,y
        sta Map,y
        ldx Limit
DoneUp
        rts
        include "tables.inc"
        if * > $10000
        err
        endif
