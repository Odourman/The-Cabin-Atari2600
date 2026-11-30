        processor 6502
; R3: occupancy + one orientation bit per potential cell.
; G1 induced-chain invariant: an internal cell has exactly two neighbors.
; The orientation bit selects the higher numeric neighbor as successor.
; Roots/tips do not need orientation. Stale bits on empty cells are ignored.
; Cut starts at the hit, follows the successor, and resolves owner at the tip.
; No run count or fixed gameplay path-length limit.
Map = $80
Orient = $97
Tip = $AE
Target = $B0
Owner = $B1
Current = $B2
PrevCut = $B3
LowNbr = $B4
HighNbr = $B5
LowDir = $B6
HighDir = $B7
NextCell = $B8
NextDir = $B9
NewCell = $BA
        org $F000
Entry
        jsr Cut
Stop
        brk
GrowEntry
        jsr Grow
GrowStop
        brk
Cut
        ldx Target
        cpx #184
        bcs Miss
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq Miss
        jsr ScanNeighbors
        ldx Target
        cpx Tip
        beq Terminal
        cpx Tip+1
        beq Terminal
        cpx #0
        beq Root
        cpx #183
        beq Root
        ldy ByteIndex,x
        lda Orient,y
        and CellMask,x
        beq LowSuccessor
        lda LowNbr
        sta PrevCut
        lda HighNbr
        sta NextCell
        lda HighDir
        sta NextDir
        jmp StartCut
LowSuccessor
        lda HighNbr
        sta PrevCut
        jmp ChooseLow
Root
        lda #$ff
        sta PrevCut
ChooseLow
        lda LowNbr
        sta NextCell
        lda LowDir
        sta NextDir
StartCut
        ldx Target
        jsr Erase
        ldx NextCell
        lda NextDir
        cmp #1
        bcs StartNotRight
        jmp LoopRight
StartNotRight
        bne StartNotLeft
        jmp LoopLeft
StartNotLeft
        cmp #2
        bne StartUp
        jmp LoopDown
StartUp
        jmp LoopUp
Terminal
        lda LowNbr
        cmp #184
        bne TerminalPrev
        lda #$ff
TerminalPrev
        sta PrevCut
        jsr Erase
        jmp FinishTip
Miss
        clc
        rts
Erase
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        rts
FinishTip
        ldy #0
        cpx Tip
        beq SaveOwner
        iny
        cpx Tip+1
        beq SaveOwner
        brk ; invariant failure, harness rejects unexpected stack writes
SaveOwner
        sty Owner
        lda PrevCut
        sta Tip,y
        sec
        rts
ScanNeighbors
        lda #184
        sta LowNbr
        sta HighNbr
        ldx Target
        lda NbrUp,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq ScanNoUp
        lda #3
        jsr RecordNeighbor
ScanNoUp
        ldx Target
        lda NbrLeft,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq ScanNoLeft
        lda #1
        jsr RecordNeighbor
ScanNoLeft
        ldx Target
        lda NbrRight,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq ScanNoRight
        lda #0
        jsr RecordNeighbor
ScanNoRight
        ldx Target
        lda NbrDown,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq ScanNoDown
        lda #2
        jsr RecordNeighbor
ScanNoDown
        rts
RecordNeighbor
        ldy LowNbr
        cpy #184
        bne RecordHigh
        stx LowNbr
        sta LowDir
        rts
RecordHigh
        stx HighNbr
        sta HighDir
        rts
; Append one host-approved G1 cell. This implements representation maintenance,
; adjacency/root checks and occupancy checks, NOT the G1 clearance decision.
Grow
        ldx Target
        cpx #184
        bcs GrowMiss
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne GrowMiss
        ldy Owner
        cpy #2
        bcs GrowMiss
        stx NewCell
        ldx Tip,y
        cpx #$ff
        bne GrowCheckAdjacent
        lda RootId,y
        cmp NewCell
        bne GrowMiss
        jmp GrowPlace
GrowCheckAdjacent
        lda NbrRight,x
        cmp NewCell
        beq GrowAdjacent
        lda NbrLeft,x
        cmp NewCell
        beq GrowAdjacent
        lda NbrDown,x
        cmp NewCell
        beq GrowAdjacent
        lda NbrUp,x
        cmp NewCell
        beq GrowAdjacent
GrowMiss
        clc
        rts
GrowAdjacent
        stx Target
        jsr ScanNeighbors
        ldx Target
        ldy ByteIndex,x
        lda LowNbr
        cmp NewCell
        bcc SetOrientation
        lda Orient,y
        and ClearMask,x
        jmp SaveOrientation
SetOrientation
        lda Orient,y
        ora CellMask,x
SaveOrientation
        sta Orient,y
GrowPlace
        ldx NewCell
        stx Target
        ldy ByteIndex,x
        lda Map,y
        ora CellMask,x
        sta Map,y
        lda Orient,y
        and ClearMask,x
        sta Orient,y
        ldy Owner
        txa
        sta Tip,y
        sec
        rts
RootId
        byte 0,183
LoopRight
        if GROUPED
        ldy ByteIndex,x
        lda Map,y
        and GroupMaskRight,x
        cmp GroupMaskRight,x
        bne SingleRight
        eor #$ff
        and Map,y
        sta Map,y
        lda LastRight,x
        tax
        stx Current
        lda NbrRight,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne LoopRight
        jmp TurnRight
        endif
SingleRight
        stx Current
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        lda NbrRight,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne SingleRight
TurnRight
        ldx Current
        lda NbrDown,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq NoRightDown
        jmp LoopDown
NoRightDown
        ldx Current
        lda NbrUp,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq NoRightUp
        jmp LoopUp
NoRightUp
        ldx Current
        jmp FinishTip

LoopLeft
        if GROUPED
        ldy ByteIndex,x
        lda Map,y
        and GroupMaskLeft,x
        cmp GroupMaskLeft,x
        bne SingleLeft
        eor #$ff
        and Map,y
        sta Map,y
        lda LastLeft,x
        tax
        stx Current
        lda NbrLeft,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne LoopLeft
        jmp TurnLeft
        endif
SingleLeft
        stx Current
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        lda NbrLeft,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne SingleLeft
TurnLeft
        ldx Current
        lda NbrDown,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq NoLeftDown
        jmp LoopDown
NoLeftDown
        ldx Current
        lda NbrUp,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq NoLeftUp
        jmp LoopUp
NoLeftUp
        ldx Current
        jmp FinishTip

LoopDown
        if GROUPED
        ldy ByteIndex,x
        lda Map,y
        and GroupMaskDown,x
        cmp GroupMaskDown,x
        bne SingleDown
        eor #$ff
        and Map,y
        sta Map,y
        lda LastDown,x
        tax
        stx Current
        lda NbrDown,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne LoopDown
        jmp TurnDown
        endif
SingleDown
        stx Current
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        lda NbrDown,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne SingleDown
TurnDown
        ldx Current
        lda NbrRight,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq NoDownRight
        jmp LoopRight
NoDownRight
        ldx Current
        lda NbrLeft,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq NoDownLeft
        jmp LoopLeft
NoDownLeft
        ldx Current
        jmp FinishTip

LoopUp
        if GROUPED
        ldy ByteIndex,x
        lda Map,y
        and GroupMaskUp,x
        cmp GroupMaskUp,x
        bne SingleUp
        eor #$ff
        and Map,y
        sta Map,y
        lda LastUp,x
        tax
        stx Current
        lda NbrUp,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne LoopUp
        jmp TurnUp
        endif
SingleUp
        stx Current
        ldy ByteIndex,x
        lda Map,y
        and ClearMask,x
        sta Map,y
        lda NbrUp,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        bne SingleUp
TurnUp
        ldx Current
        lda NbrRight,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq NoUpRight
        jmp LoopRight
NoUpRight
        ldx Current
        lda NbrLeft,x
        tax
        ldy ByteIndex,x
        lda Map,y
        and CellMask,x
        beq NoUpLeft
        jmp LoopLeft
NoUpLeft
        ldx Current
        jmp FinishTip
        include "tables.inc"
        if * > $10000
        err
        endif
