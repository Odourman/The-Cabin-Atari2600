        processor 6502
; Isolated diagnostic only. H1 Base/Length/Limit/Partial semantics.
Base=$80
Length=$82
Limit=$84
Partial=$86
Owner=$88
Ptr=$89
Tmp=$8B
CodeA=$8C
CodeB=$8D
Row=$8E
Phase=$8F
Step=$90
MonPtr=$91
Lane=$93
Mix0=$94
Mix1=$A1
Mix2=$AE
Mix3=$BB
DrawMix0=(Mix0-$F4)&$FF
DrawMix1=(Mix1-$F4)&$FF
DrawMix2=(Mix2-$F4)&$FF
DrawMix3=(Mix3-$F4)&$FF
        org $F000
Start
        sei
        cld
        ldx #$FF
        txs
        lda #0
        ldx #$7F
ClearRAM
        sta $80,x
        dex
        bpl ClearRAM
        ldx #$2C
ClearTIA
        sta $00,x
        dex
        bpl ClearTIA
        lda BaseA
        sta Base
        lda BaseB
        sta Base+1
Frame
        lda #2
        sta $02
        sta $01
        sta $00
        sta $02
        sta $02
        sta $02
        lda #0
        sta $00
        lda #43
        sta $0296
        jsr Update
        ldx #0
        jsr SyncTip
        ldx #1
        jsr SyncTip
        lda #$2A
        sta $09
        lda #$24
        sta $08
        lda #$1E
        sta $06
        lda #0
        sta $04
        sta $05
        sta $0A
        sta $1B
        sta $1C
        lda #1
        sta $26
        lda #76
        ldx #0
        jsr Position
        ldx Phase
        lda ActorLo,x
        sta MonPtr
        lda ActorHi,x
        sta MonPtr+1
        lda ActorInk,x
        sta $07
        lda ActorSize,x
        sta $05
        lda ActorX,x
        ldx #1
        jsr Position
        sta $02
        sta $2A
        sta $02
        sta $2B
WaitBlank
        lda $0285
        bpl WaitBlank
        sta $02
        lda #0
        sta $01
        lda #$C0
        sta $0D
        lda #$E0
        sta $0E
        lda #$1E
        sta $0F
        jsr Produce
        ldy #5
Top
        sta $02
        dey
        bne Top
        ldy #0
        lda (MonPtr),y
        sta $1C
        ldx #$F4
        jmp Floor
; Native row producer from H1 path/limit/partial representation.
SyncTip
        lda Base,x
        sta Limit,x
        cpx #0
        beq SStart
        ora #12
        sta Limit,x
SStart
        lda Length,x
        bne SLive
        sta Partial,x
        rts
SLive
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
        sta Tmp
        lda (Ptr),y
        sta Partial,x
        ldy Limit,x
SRow
        cpx #0
        bne SBottom
        iny
        bne STest
SBottom
        dey
STest
        lda Entries,y
        cmp Tmp
        bcc SAccept
        bne SEnd
SAccept
        tya
        sta Limit,x
        jmp SRow
SEnd
        rts
Produce
        lda #0
        sta Row
PRow
        sta $02
        lda Row
        clc
        adc Base
        tax
        cpx Limit
        beq PPartA
        bcs PEmptyA
        lda FullRows,x
        jmp PStoreA
PPartA  lda Partial
        jmp PStoreA
PEmptyA lda #0
PStoreA sta CodeA
        lda Row
        clc
        adc Base+1
        tax
        cpx Limit+1
        beq PPartB
        bcc PEmptyB
        lda FullRows,x
        jmp PStoreB
PPartB  lda Partial+1
        jmp PStoreB
PEmptyB lda #0
PStoreB sta CodeB
        sta $02
        ldx CodeA
        ldy CodeB
        lda Mask0,x
        ora Mask0,y
        ora #$E0
        ldx Row
        sta Mix0,x
        ldx CodeA
        lda Mask1,x
        ora Mask1,y
        ldx Row
        sta Mix1,x
        sta $02
        ldx CodeA
        lda Mask2,x
        ora Mask2,y
        ldx Row
        sta Mix2,x
        ldx CodeA
        lda Mask3,x
        ora Mask3,y
        ldx Row
        sta Mix3,x
        inc Row
        lda Row
        cmp #13
        bne PRow
        rts
; Programmed growth/cut/regrowth of legal H1 prefixes (NOT AI/gameplay).
; Lane0 paths 5/9 max joint witness 47/15; lane1 upper length50;
; lane2 lower length49. Three phases cycle RR3 object requests.
Update
        inc Phase
        lda Phase
        cmp #3
        bcc PhOK
        lda #0
        sta Phase
PhOK
        inc Step
        lda Step
        cmp #100
        bcc StepOK
        lda #0
        sta Step
        sta Length
        sta Length+1
        inc Lane
        lda Lane
        cmp #LaneCount
        bcc SetLane
        lda #0
        sta Lane
SetLane
        tax
        lda BaseA,x
        sta Base
        lda BaseB,x
        sta Base+1
StepOK
        ldx Lane
        lda Step
        cmp #55
        bne NotCut
        lda #0
        sta Length
        sta Length+1
        rts
NotCut
        lda Length
        cmp MaxA,x
        bcs NoA
        inc Length
NoA
        lda Length+1
        cmp MaxB,x
        bcs NoB
        inc Length+1
NoB
        rts
        IF EXHAUSTIVE = 1
LaneCount = 19
BaseA byte 80,0,0,0,16,32,48,64,80,96,112,0,0,0,0,0,0,0,0
BaseB byte 144,144,208,128,128,128,128,128,128,128,128,128,144,160,176,192,208,224,240
MaxA byte 47,50,0,50,40,39,28,43,49,48,47,0,0,0,0,0,0,0,0
MaxB byte 15,0,49,0,0,0,0,0,0,0,0,43,42,37,24,42,49,47,44
        ELSE
LaneCount = 3
BaseA byte 80,0,0
BaseB byte 144,144,208
MaxA byte 47,50,0
MaxB byte 15,0,49
        ENDIF
ActorLo byte <Mon0Data,<Mon1Data,<AxeData
ActorHi byte >Mon0Data,>Mon1Data,>AxeData
ActorInk byte 0,0,$0C
ActorSize byte 5,5,0
ActorX byte 44,108,84
Position
        sta $02
        sec
PosLoop sbc #15
        bcs PosLoop
        eor #7
        asl
        asl
        asl
        asl
        sta $20,x
        sta $10,x
        rts
; Four independent masks. PF0L constant; PF2R constant.
; All rows use same H1 catalogue masks. A temporal variant masks even rows.
        MAC DRAW
        sta $02
        lda #$C0
        sta $0D
        IF {1} = 1
        lda DrawMix0,x
        ELSE
        lda #$E0
        nop
        ENDIF
        sta $0E
        IF {1} = 1
        lda DrawMix1,x
        ELSE
        lda #0
        nop
        ENDIF
        sta $0F
        lda GirlData,y
        sta $1B
        lda #$C6
        byte $8D,$08,$00
        IF {1} = 1
        lda DrawMix2,x
        ELSE
        lda #0
        nop
        ENDIF
        sta $0D
        IF {1} = 1
        lda DrawMix3,x
        ELSE
        lda #0
        nop
        ENDIF
        sta $0E
        iny
        lda (MonPtr),y
        sta $1C
        lda #$1E
        sta $0F
        lda #$24
        sta $08
        ENDM
Floor
        DRAW CONTINUOUS
        DRAW 1
        DRAW CONTINUOUS
        DRAW 1
        DRAW CONTINUOUS
        DRAW 1
        DRAW CONTINUOUS
        DRAW 1
        inx
        beq LastFour
        jmp Floor
LastFour
        DRAW CONTINUOUS
        DRAW 1
        DRAW CONTINUOUS
        DRAW 1
FloorDone
        sta $02
        lda #0
        sta $1B
        sta $1C
        sta $0D
        sta $0E
        sta $0F
        ldy #46
Bottom
        sta $02
        dey
        bne Bottom
        sta $02
        lda #2
        sta $01
        ldx #29
Over
        sta $02
        dex
        bne Over
        jmp Frame
        include "tables.inc"
        include "art.inc"
        echo "END",*
        if * > $FFFA
        err
        endif
        org $FFFA
        word Start,Start,Start
