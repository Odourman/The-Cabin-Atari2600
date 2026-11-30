; G3 directed adjacent-pair bitmap. All 184 G1 cells, no path-length cap.
; Each pair is an actual orthogonal edge. With two occupied members its bit
; orients that edge; with one occupied member it chooses the higher/lower
; successor among the two neighbors of an internal cell. Tips/roots ignore bit.
Current = V0
PrevCut = V1
LowNbr = V2
HighNbr = Temp
LowDir = Temp2
HighDir = Temp3
NextCell = AxeX
NextDir = AxeY
Owner = V3
Target = CutTarget
CutBank0
        jsr CutCore
        jmp ToB2CutReturn
GrowBank0
        stx Owner
        jsr GrowCore
        jmp ToB2GrowReturn
CutCore
        ldx Target
        cpx #184
        bcc CutCheck
        rts
CutCheck
        ldy CellByte,x
        lda CellMask,x
        and VineMap,y
        bne CutOccupied
        rts
CutOccupied
        ; If the cut hits the root and the other chain is empty, clear the
        ; entire shared occupancy directly. No length-dependent walk needed.
        cpx #0
        bne FastRootBottom
        ldy #1
        bne FastRootCheck
FastRootBottom
        cpx #183
        bne GeneralCut
        ldy #0
FastRootCheck
        lda TipId,y
        cmp #$FF
        bne GeneralCut
        tya
        eor #1
        tay
        ldx TipId,y
        lda #$FF
        sta PrevCut
        lda #0
        ldy #26
FastRootErase
        sta VineMap,y
        dey
        bpl FastRootErase
        jmp FinishTip
GeneralCut
        jsr ScanNeighbors
        ldx Target
        cpx TipId
        bne NotTip0
        jmp Terminal
NotTip0
        cpx TipId+1
        bne NotTip1
        jmp Terminal
NotTip1
        cpx #0
        beq Root
        cpx #183
        beq Root
        jsr PairInfo
        ldx Target
        txa
        eor #1
        tax
        stx PartnerId
        ldy CellByte,x
        lda CellMask,x
        and VineMap,y
        bne Paired
        lda PairValue
        bne HighSuccessor
        beq LowSuccessor
Paired
        lda Target
        and #1
        eor PairValue
        ; A=1 if the partner is the successor, 0 if predecessor.
        beq PartnerIncoming
        ldx PartnerId
        cpx HighNbr
        beq HighSuccessor
        bne LowSuccessor
PartnerIncoming
        ldx PartnerId
        cpx HighNbr
        beq LowSuccessor
HighSuccessor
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
        lda #$FF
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
        lda #$FF
TerminalPrev
        sta PrevCut
        ldx Target
        jsr Erase
        jmp FinishTip
Erase
        ldy CellByte,x
        lda CellMask,x
        eor #$FF
        and VineMap,y
        sta VineMap,y
        rts
FinishTip
        ldy #0
        cpx TipId
        beq SaveOwner
        iny
        cpx TipId+1
        bne BadCut
SaveOwner
        sty Owner
        lda PrevCut
        sta TipId,y
        cmp #$FF
        beq RootDirection
        sta Target
        jsr ScanNeighbors
        lda LowNbr
        cmp #184
        beq RootDirection
        lda LowDir
        eor #1
        jmp SafeDirection
RootDirection
        ldx Owner
        txa
        clc
        adc #2
SafeDirection
        ora #$40
        ldx Owner
        sta VineState,x
        lda #$FF
        sta Target
        jsr NextRand
        and #31
        clc
        adc #120
        sta GrowTimer,x
        sec
        rts
BadCut
        ; Only reachable if the induced-chain invariant was broken.
        lda #$FF
        sta Target
        clc
        rts
ScanNeighbors
        lda #184
        sta LowNbr
        sta HighNbr
        ldx Target
        jsr NeighborUp
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoScanUp
        lda #3
        jsr RecordNeighbor
NoScanUp
        ldx Target
        lda NbrLeft,x
        tax
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoScanLeft
        lda #1
        jsr RecordNeighbor
NoScanLeft
        ldx Target
        lda NbrRight,x
        tax
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoScanRight
        lda #0
        jsr RecordNeighbor
NoScanRight
        ldx Target
        jsr NeighborDown
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoScanDown
        lda #2
        jsr RecordNeighbor
NoScanDown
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
PairInfo
        ; X = cell ID, output PairIndex/PairBit and boolean PairValue.
        txa
        lsr
        and #7
        tay
        lda PairMasks,y
        sta PairBit
        txa
        lsr
        lsr
        lsr
        lsr
        tay
        sty PairIndex
        lda Orient,y
        and PairBit
        beq PairZero
        lda #1
PairZero
        sta PairValue
        rts
PairMasks
        byte 1,2,4,8,16,32,64,128
GrowCore
        ldx Target
        cpx #184
        bcc GrowCheck
        rts
GrowCheck
        stx NewCell
        ldy CellByte,x
        lda CellMask,x
        and VineMap,y
        bne GrowReject
        ldy Owner
        ldx TipId,y
        cpx #$FF
        beq GrowPlace
        stx Target
        jsr PairInfo
        ldx Target
        txa
        eor #1
        tax
        cpx NewCell
        beq GrowPairEdge
        ldy CellByte,x
        lda CellMask,x
        and VineMap,y
        bne GrowPlace
        ; Old tip is singleton, becomes an internal cell unless root.
        jsr ScanNeighbors
        lda LowNbr
        cmp NewCell
        bcc SetPair
        bcs ClearPair
GrowPairEdge
        lda Target
        and #1
        beq SetPair
ClearPair
        ldy PairIndex
        lda PairBit
        eor #$FF
        and Orient,y
        sta Orient,y
        jmp GrowPlace
SetPair
        ldy PairIndex
        lda PairBit
        ora Orient,y
        sta Orient,y
GrowPlace
        ldx NewCell
        ldy CellByte,x
        lda CellMask,x
        ora VineMap,y
        sta VineMap,y
        txa
        ldx Owner
        sta TipId,x
        lda #$FF
        sta Target
        jsr NextRand
        and #63
        clc
        adc #180
        sta GrowTimer,x
        sec
        rts
GrowReject
        ldx Owner
        lda #$FF
        sta Target
        clc
        rts
LoopRight
        cpx #2
        bcc SingleRight
        cpx #182
        bcs SingleRight
        txa
        and #1
        bne SingleRight
        ldy CellByte,x
        lda CellMask+1,x
        and VineMap,y
        beq SingleRight
        lda CellMask,x
        ora CellMask+1,x
        eor #$FF
        and VineMap,y
        sta VineMap,y
        inx
        jmp AdvanceRight
SingleRight
        ldy CellByte,x
        lda CellMask,x
        eor #$FF
        and VineMap,y
        sta VineMap,y
AdvanceRight
        stx Current
        lda NbrRight,x
        tax
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        bne LoopRight
        ldx Current
        jsr NeighborDown
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoRightDown
        jmp LoopDown
NoRightDown
        ldx Current
        jsr NeighborUp
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoRightUp
        jmp LoopUp
NoRightUp
        ldx Current
        jmp FinishTip
LoopLeft
        cpx #2
        bcc SingleLeft
        cpx #182
        bcs SingleLeft
        txa
        and #1
        beq SingleLeft
        ldy CellByte,x
        lda CellMask-1,x
        and VineMap,y
        beq SingleLeft
        lda CellMask,x
        ora CellMask-1,x
        eor #$FF
        and VineMap,y
        sta VineMap,y
        dex
        jmp AdvanceLeft
SingleLeft
        ldy CellByte,x
        lda CellMask,x
        eor #$FF
        and VineMap,y
        sta VineMap,y
AdvanceLeft
        stx Current
        lda NbrLeft,x
        tax
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        bne LoopLeft
        ldx Current
        jsr NeighborDown
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoLeftDown
        jmp LoopDown
NoLeftDown
        ldx Current
        jsr NeighborUp
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoLeftUp
        jmp LoopUp
NoLeftUp
        ldx Current
        jmp FinishTip
LoopDown
SingleDown
        ldy CellByte,x
        lda CellMask,x
        eor #$FF
        and VineMap,y
        sta VineMap,y
AdvanceDown
        stx Current
        ; Regular rows are exactly twenty consecutive IDs apart.
        cpx #2
        bcc SlowDown
        cpx #162
        bcs SlowDown
        txa
        adc #20          ; carry clear from CPX #162
        tax
        jmp CheckDown
SlowDown
        jsr NeighborDown
CheckDown
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        bne LoopDown
        ldx Current
        lda NbrRight,x
        tax
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoDownRight
        jmp LoopRight
NoDownRight
        ldx Current
        lda NbrLeft,x
        tax
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoDownLeft
        jmp LoopLeft
NoDownLeft
        ldx Current
        jmp FinishTip
LoopUp
SingleUp
        ldy CellByte,x
        lda CellMask,x
        eor #$FF
        and VineMap,y
        sta VineMap,y
AdvanceUp
        stx Current
        cpx #22
        bcc SlowUp
        cpx #182
        bcs SlowUp
        txa
        sbc #19          ; carry clear from CPX #182: subtract 20
        tax
        jmp CheckUp
SlowUp
        jsr NeighborUp
CheckUp
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        bne LoopUp
        ldx Current
        lda NbrRight,x
        tax
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoUpRight
        jmp LoopRight
NoUpRight
        ldx Current
        lda NbrLeft,x
        tax
        ldy CellByte,x
        lda VineMap,y
        and CellMask,x
        beq NoUpLeft
        jmp LoopLeft
NoUpLeft
        ldx Current
        jmp FinishTip
NeighborDown
        cpx #2
        bcc DownRoot
        cpx #162
        bcs DownEdge
        txa
        clc
        adc #20
        tax
        rts
DownRoot
        cpx #0
        bne DownRootSecond
        inx
        rts
DownRootSecond
        ldx #12
        rts
DownEdge
        cpx #172
        beq DownTo182
        cpx #182
        beq DownTo183
        ldx #184
        rts
DownTo182
        ldx #182
        rts
DownTo183
        ldx #183
        rts
NeighborUp
        cpx #22
        bcc UpEdge
        cpx #182
        bcs UpRoot
        txa
        sec
        sbc #20
        tax
        rts
UpEdge
        cpx #12
        beq UpTo1
        cpx #1
        beq UpTo0
        ldx #184
        rts
UpTo1
        ldx #1
        rts
UpTo0
        ldx #0
        rts
UpRoot
        cpx #182
        beq UpTo172
        cpx #183
        beq UpTo182
        ldx #184
        rts
UpTo172
        ldx #172
        rts
UpTo182
        ldx #182
        rts
        include "fastcut_tables.inc"
CutServiceEnd
