        org $F000
Logic
        lda InitFlag
        beq Init
        lda $0282
        and #1
        bne NoReset
Init
        lda #1
        sta InitFlag
        lda #0
        sta Length
        sta Length+1
        sta Partial
        sta Partial+1
        sta Captured
        sta Edges
        sta PrevFire
        sta Cool
        sta Safe
        sta Safe+1
        sta Tick
        sta Cuts
        sta Switches
        sta Growth
        sta MonHits
        lda #13
        sta GirlX
        lda #5
        sta GirlY
        lda #4
        sta MonX
        lda #7
        sta MonY
        lda #0
        sta MonDir
        sta Aim
        jsr Random
        and #7
        asl
        asl
        asl
        asl
        sta Base
        sta Limit
        jsr Random
        and #7
        ora #8
        asl
        asl
        asl
        asl
        sta Base+1
        ora #12
        sta Limit+1
        lda #8
        sta Timer
        lda #12
        sta Timer+1
NoReset
        inc Tick
        lda Cool
        beq CoolDone
        dec Cool
CoolDone
        ; Actual joystick cell movement, 8 frames per step.
        lda Tick
        and #7
        beq MoveInput
        jmp Fire
MoveInput
        lda $0280
        sta Tmp
        lda GirlX
        sta QX
        lda GirlY
        sta QY
        lda Tmp
        and #$80
        bne NotRight
        lda #0
        sta Aim
        lda QX
        cmp #25
        bcs MoveTry
        inc QX
        bne MoveTry
NotRight
        lda Tmp
        and #$40
        bne NotLeft
        lda #1
        sta Aim
        lda QX
        beq MoveTry
        dec QX
        jmp MoveTry
NotLeft
        lda Tmp
        and #$20
        bne NotDown
        lda #2
        sta Aim
        lda QY
        cmp #12
        bcs MoveTry
        inc QY
        bne MoveTry
NotDown
        lda Tmp
        and #$10
        bne Fire
        lda #3
        sta Aim
        lda QY
        beq MoveTry
        dec QY
MoveTry
        lda Captured
        bne Fire
        jsr HitCell
        bcc MoveFree
        ldx HitOwner
        lda Safe,x
        bne Fire
        lda HitIndex
        clc
        adc #1
        cmp Length,x
        bne Fire
        txa
        clc
        adc #1
        sta Captured
        lda #0
        sta Edges
        jmp Fire
MoveFree
        lda QX
        sta GirlX
        lda QY
        sta GirlY
Fire
        lda $0C
        bmi Released
        lda Captured
        beq NormalFire
        lda PrevFire
        bne GrowthPhase
        jmp Attack
NormalFire
        lda Cool
        bne SetHeld
Attack
        lda #1
        sta PrevFire
        lda #12
        sta Cool
        ; Adjacent target in aim direction. Monster takes priority.
        ldx Aim
        lda GirlX
        clc
        adc DX,x
        sta QX
        lda GirlY
        clc
        adc DY,x
        sta QY
        lda QX
        cmp MonX
        bne NoMonsterHit
        lda QY
        cmp MonY
        bne NoMonsterHit
        inc MonHits
        lda MonDir
        eor #1
        sta MonDir
        jmp GrowthPhase
NoMonsterHit
        lda Captured
        beq NormalCut
        inc Edges
        lda Edges
        cmp #3
        bcc GrowthPhase
        ldx Captured
        dex
        lda Length,x
        beq EscapeDone
        sec
        sbc #1
        sta HitIndex
        stx HitOwner
        jsr Cut
EscapeDone
        lda #0
        sta Captured
        sta Edges
        jmp GrowthPhase
NormalCut
        jsr HitCell
        bcc GrowthPhase
        jsr Cut
        jmp GrowthPhase
SetHeld
        lda #1
        sta PrevFire
        bne GrowthPhase
Released
        lda #0
        sta PrevFire
GrowthPhase
        ; One independent vine timer per frame, alternating owners.
        lda Tick
        and #1
        tax
        stx Owner
        txa
        clc
        adc #1
        cmp Captured
        beq MonsterMove
        dec Timer,x
        bne MonsterMove
        lda #0
        sta Safe,x
        jsr Grow
MonsterMove
        ; Slow patrol demonstrates actual collision consumer.
        lda Tick
        and #15
        bne LogicDone
        ldx MonDir
        lda MonX
        clc
        adc DX,x
        sta QX
        lda MonY
        sta QY
        lda QX
        cmp #26
        bcs TurnMonster
        jsr HitCell
        bcs TurnMonster
        lda QX
        sta MonX
        jmp LogicDone
TurnMonster
        lda MonDir
        eor #1
        sta MonDir
LogicDone
        jmp ToRender
; GetRow: X owner, Y row, A span code. X and Y preserved.
GetRow
        tya
        clc
        adc Base,x
        cmp Limit,x
        beq GetPartial
        cpx #0
        bne GetBottom
        cmp Limit,x
        bcs EmptyRow
        bcc FullRow
GetBottom
        cmp Limit,x
        bcc EmptyRow
FullRow
        sty Tmp2
        tay
        lda FullRows,y
        ldy Tmp2
        rts
GetPartial
        lda Partial,x
        rts
EmptyRow
        lda #0
        rts
; Actual occupancy and O(1) hit index from row entry and direction.
HitCell
        lda QX
        cmp #26
        bcs Miss
        lda QY
        cmp #13
        bcs Miss
        ldx #1
HitLoop
        ldy QY
        jsr GetRow
        tay
        beq HitNext
        lda QX
        cmp SpanLo,y
        bcc HitNext
        cmp SpanHi,y
        bcc HitFound
        bne HitNext
HitFound
        stx HitOwner
        lda QY
        clc
        adc Base,x
        tay
        lda Starts,y
        bmi HitLeft
        sta Tmp
        lda QX
        sec
        sbc Tmp
        jmp HitAdd
HitLeft
        and #127
        sec
        sbc QX
HitAdd
        clc
        adc Entries,y
        sta HitIndex
        sec
        rts
HitNext
        dex
        bpl HitLoop
Miss
        clc
        rts
Cut
        ldx HitOwner
        stx Owner
        lda HitIndex
        sta Length,x
        jsr ChooseAlternate
        jsr SyncTip
        ldx Owner
        lda #1
        sta Safe,x
        jsr Random
        and #15
        clc
        adc #60
        sta Timer,x
        inc Cuts
        rts
; Exact prefix compatibility table. Random start, search 7 alternatives.
ChooseAlternate
        ldx Owner
        lda Base,x
        sta OldBase
        lsr
        sta Tmp
        jsr Random
        and #7
        sta Candidate
        lda #8
        sta Probe
AltLoop
        lda Candidate
        ora Tmp
        tay
        lda LCP,y
        cmp Length,x
        bcc AltNext
        lda Candidate
        asl
        asl
        asl
        asl
        cpx #0
        beq AltTop
        ora #128
AltTop
        cmp OldBase
        beq AltNext
        sta Base,x
        inc Switches
        rts
AltNext
        inc Candidate
        lda Candidate
        and #7
        sta Candidate
        dec Probe
        bne AltLoop
        rts
; Reconstruct only current row code, no occupancy map rebuild.
SyncTip
        ldx Owner
        lda Base,x
        sta Limit,x
        cpx #0
        beq SyncStart
        ora #12
        sta Limit,x
SyncStart
        lda Length,x
        bne SyncLive
        sta Partial,x
        rts
SyncLive
        lda Base,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda PrefixLo,y
        sta Ptr
        lda PrefixHi,y
        sta Ptr+1
        lda Length,x
        sec
        sbc #1
        tay
        lda (Ptr),y
        sta Partial,x
        ; Find the last row whose entry is <= length-1.
        lda Length,x
        sec
        sbc #1
        sta Tmp
        lda Limit,x
        tay
SyncRow
        cpx #0
        bne SyncBottom
        iny
        bne SyncTest
SyncBottom
        dey
SyncTest
        lda Entries,y
        cmp Tmp
        bcc SyncAccept
        bne SyncEnd
SyncAccept
        tya
        sta Limit,x
        jmp SyncRow
SyncEnd
        rts
Grow
        ldx Owner
        lda Length,x
        sta OldLen
        lda Base,x
        lsr
        lsr
        lsr
        lsr
        tay
        lda Length,x
        cmp PathLength,y
        bcc GrowAvailable
        jmp GrowBlocked
GrowAvailable
        inc Length,x
        jsr SyncTip
        ldx Owner
        lda Limit,x
        and #15
        sta QY
        ldy Limit,x
        lda Starts,y
        bmi GrowLeft
        ldy Partial,x
        lda SpanHi,y
        jmp GrowCol
GrowLeft
        ldy Partial,x
        lda SpanLo,y
GrowCol
        sta QX
        cmp MonX
        bne CheckOther
        lda QY
        cmp MonY
        beq UndoGrow
CheckOther
        ; Conservative other-vine clearance: +/-3 cols, +/-2 rows.
        ; Stronger than directed clearance, so no legal passage gets narrower.
        lda QX
        sec
        sbc #3
        bcs LoXOK
        lda #0
LoXOK
        sta LoX
        lda QX
        clc
        adc #3
        sta HiX
        lda QY
        sec
        sbc #2
        bcs LoYOK
        lda #0
LoYOK
        sta LoY
        lda QY
        clc
        adc #2
        cmp #13
        bcc HiYOK
        lda #12
HiYOK
        sta HiY
        lda Owner
        eor #1
        tax
        ldy LoY
OtherRows
        jsr GetRow
        beq OtherNext
        sty Probe
        tay
        lda SpanLo,y
        cmp HiX
        bcc OtherHigh
        bne OtherRestore
OtherHigh
        lda SpanHi,y
        cmp LoX
        bcs UndoGrow
OtherRestore
        ldy Probe
OtherNext
        cpy HiY
        beq GrowthOK
        iny
        bne OtherRows
GrowthOK
        inc Growth
        ldx Owner
        lda #40
        sta Timer,x
        lda QX
        cmp GirlX
        bne GrowDone
        lda QY
        cmp GirlY
        bne GrowDone
        lda Captured
        bne GrowDone
        txa
        clc
        adc #1
        sta Captured
        lda #0
        sta Edges
GrowDone
        rts
UndoGrow
        ldx Owner
        lda OldLen
        sta Length,x
GrowBlocked
        jsr ChooseAlternate
        jsr SyncTip
        ldx Owner
        lda #20
        sta Timer,x
        rts
Random
        lda Rand
        lsr
        bcc SaveRandom
        eor #$B4
SaveRandom
        sta Rand
        rts
DX
        byte 1,255,0,0
DY
        byte 0,0,1,255
        include "logic_data.inc"
LogicEnd
