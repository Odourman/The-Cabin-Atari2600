        processor 6502
Input=$EE
Cool=$94
PrevFire=$93
CounterLo=$80
CounterHi=$81
Failures=$82
CaseIn=$83
A1=$84
P1=$85
T1=$86
Prev1=$87
A2=$88
P2=$89
T2=$8A
Prev2=$8B
Expected=$8C
        org $F000
Start
        sei
        cld
        ldx #$FF
        txs
        lda #0
        ldx #127
Clear   sta $80,x
        dex
        bpl Clear
        lda #2
        sta $01
CaseLoop
        ldx CounterHi
        lda Inputs,x
        sta Input
        lda CounterLo
        sta Cool
        lda #77
        sta PrevFire
        clc
        clv
        lda #255
        sta $0294
        jsr Orig
        sta A1
        php
        pla
        sta P1
        lda $0284
        sta T1
        lda PrevFire
        sta Prev1
        lda #77
        sta PrevFire
        clc
        clv
        lda #255
        sta $0294
        jsr Fast
        sta A2
        php
        pla
        sta P2
        lda $0284
        sta T2
        lda PrevFire
        sta Prev2
        lda #0
        sta Expected
        lda Input
        bmi Check
        lda Cool
        beq Check
        lda #5
        sta Expected
Check   lda T2
        sec
        sbc T1
        cmp Expected
        bne Fail
        lda A1
        cmp A2
        bne Fail
        lda P1
        cmp P2
        bne Fail
        lda Prev1
        cmp Prev2
        bne Fail
        jmp Next
Fail    lda #1
        sta Failures
Next    inc CounterLo
        bne CaseLoop
        inc CounterHi
        lda CounterHi
        cmp #4
        beq AllDone
        jmp CaseLoop
AllDone lda #$A5
        sta CaseIn
Frame   lda #2
        sta $01
        sta $00
        sta $02
        sta $02
        sta $02
        lda #0
        sta $00
        ldx #37
Blank   sta $02
        dex
        bne Blank
        sta $01
        lda #$C6
        ldx Failures
        beq Color
        lda #$46
Color   sta $09
        ldx #192
Vis     sta $02
        dex
        bne Vis
        lda #2
        sta $01
        ldx #30
Over    sta $02
        dex
        bne Over
        jmp Frame
Inputs byte 0,127,128,255
        org $F3EA
Orig    lda Input
        bpl OrigCool
        jmp OrigReleased
OrigCool
        lda Cool
        beq OrigAttack
        lda Cool
        beq OrigAttack
        jmp OrigDone
OrigAttack
        lda #$AA
        rts
        org $F453
OrigReleased
        lda #0
        sta PrevFire
OrigDone
        rts
        org $F5EA
Fast    lda Input
        bpl FastCool
        jmp FastReleased
FastCool
        lda Cool
        beq FastAttack
        jmp FastDone
        ds 4,$EA
FastAttack
        lda #$AA
        rts
        org $F653
FastReleased
        lda #0
        sta PrevFire
FastDone
        rts
        org $FFFA
        word Start,Start,Start
