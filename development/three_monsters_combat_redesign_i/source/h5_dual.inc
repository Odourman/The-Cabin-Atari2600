H5Dual
        jsr H5MoveGirl
        ldx #0
        stx Actor
        jsr H5MonsterAlive
        inc Actor
        ldx #1
        jsr H5MonsterAlive
        jmp ToGameReturn
H5MoveGirl
        lda #0
        sta Walk
        lda $0280
        lsr
        lsr
        lsr
        lsr
        tax
        stx JoyIndex
        lda H5AimTable,x
        bmi H5NoNewAim
        sta Aim
H5NoNewAim
        txa
        and #12
        beq H5NoNewFace
        cmp #12
        beq H5NoNewFace
        and #8
        sta Facing
H5NoNewFace
        ; Keep the same release/rearm rule as the scalar movement route.
        lda $0C
        sta Input
        bpl H5GirlInputLocked
        lda PrevFire
        beq H5GirlMayMove
H5GirlInputLocked
        rts
        ds $F06E-*,$EA
H5GirlMayMove
        lda H5AimTable,x
        bpl H5GirlMoving
        rts
H5GirlMoving
        lda GirlX
        sta OldLen
        sta RectX
        lda GirlY
        sta OldLen+1
        sta RectY
        lda #7
        sta RectW
        lda #11
        sta RectH
        lda XFrac
        clc
        adc H5DXLow,x
        lda H5DXHigh,x
        adc #0
        beq H5ProbeY
        bmi H5ProbeLeft
        adc RectW
        sta RectW
        jmp H5ProbeY
H5ProbeLeft
        adc RectX
        bcs H5ProbeLeftValid
        lda #0
H5ProbeLeftValid
        sta RectX
        lda GirlX
        sec
        sbc RectX
        adc #6
        sta RectW
H5ProbeY
        lda YFrac
        clc
        adc H5DYLow,x
        lda H5DYHigh,x
        adc #0
        beq H5GirlProbe
        bmi H5ProbeUp
        adc RectH
        sta RectH
        jmp H5GirlProbe
H5ProbeUp
        adc RectY
        bcs H5ProbeUpValid
        lda #0
H5ProbeUpValid
        sta RectY
        lda GirlY
        sec
        sbc RectY
        adc #10
        sta RectH
H5GirlProbe
        jsr H5Rect
        ldx JoyIndex
        bcc H5GirlVelocity
        txa
        ora #16
        tax
H5GirlVelocity
        lda XFrac
        clc
        adc H5DXLow,x
        sta XFrac
        lda GirlX
        adc H5DXHigh,x
        cmp #97
        bcc H5GRXStore
        bmi H5GRXZero
        lda #96
        bne H5GRXStore
H5GRXZero
        lda #0
H5GRXStore
        sta GirlX
H5GirlYVelocity
        lda YFrac
        clc
        adc H5DYLow,x
        sta YFrac
        lda GirlY
        adc H5DYHigh,x
        cmp #89
        bcc H5GRYStore
        bmi H5GRYZero
        lda #88
        bne H5GRYStore
H5GRYZero
        lda #0
H5GRYStore
        sta GirlY
H5GirlWalk
        lda GirlX
        sec
        sbc OldLen
        bne H5GRXMoving
        lda GirlY
        sbc OldLen+1
        beq H5MoveDone
        ldx #1
        bne H5GRMoving
H5GRXMoving
        ldx #0
H5GRMoving
        inc Walk
        and #1
        bne H5MoveDone
H5GRDoSweep
        jmp H5Sweep
H5MoveDone
        rts
H5MonsterAlive
        lda Stun,x
        beq H5Chase
        lda Tick
        and #1
        cmp Actor
        beq H5GRStunService
        rts
H5GRStunService
        dec Stun,x
        rts
TitleFinishGuide
        ldx #15
        lda #22
        jsr TitleRows
        ldx #32
        jsr TitleBlank
        jmp TitleFinish
        ds $F154-*,$EA
H5Chase
        lda Tick
        and #15
        cmp Actor
        bne H5ChaseSpeed
        lda MonsterX,x
        clc
        adc #MON_CENTER_X
        sta NewX
        lda MonsterY,x
        clc
        adc #MON_CENTER_Y
        sta NewY
        lda GirlX
        sec
        sbc NewX
        bcs H5ChaseAbsX
        eor #255
        clc
        adc #1
H5ChaseAbsX
        sta Tmp
        lda GirlY
        sec
        sbc NewY
        bcs H5ChaseAbsY
        eor #255
        clc
        adc #1
H5ChaseAbsY
        cmp Tmp
        bcs H5ChaseV
        lda GirlX
        cmp NewX
        lda #0
        bcs H5ChaseSet
        lda #1
        bne H5ChaseSet
H5ChaseV
        lda GirlY
        cmp NewY
        lda #2
        bcs H5ChaseSet
        lda #3
H5ChaseSet
        sta ChaseDir,x
H5ChaseSpeed
        lda SpeedAcc,x
        clc
        adc Speed,x
        sta SpeedAcc,x
        bcc H5MonsterDone
        ldy ChaseDir,x
H5MonsterAdvance
        lda MonsterX,x
        clc
        adc H5DX,y
        cmp #MON_MAX_X+1
        bcs H5MonsterBlocked
        sta NewX
        clc
        adc #MON_LEFT
        sta RectX
        lda MonsterY,x
        clc
        adc H5DY,y
        cmp #MON_MAX_Y+1
        bcs H5MonsterBlocked
        sta NewY
        sta RectY
        lda Stun,x
        bne H5MonsterAccept
        lda #MON_RIGHT-MON_LEFT
        sta RectW
        lda #MON_HEIGHT-1
        sta RectH
        jsr H5Rect
        ldx Actor
        bcc H5MonsterAccept
        inc MonsterDrag,x
        lda MonsterDrag,x
        and #3
        beq H5MonsterDone
H5MonsterAccept
        lda NewX
        sta MonsterX,x
        lda NewY
        sta MonsterY,x
H5MonsterDone
        rts
H5MonsterBlocked
        ldx Actor
        lda Stun,x
        bne H5MonsterDone
        lda ChaseDir,x
        cmp #2
        bcs H5BlockH
        lda MonsterY,x
        clc
        adc #MON_CENTER_Y
        sta Tmp
        lda GirlY
        cmp Tmp
        lda #2
        bcs H5BlockSet
        lda #3
        bne H5BlockSet
H5BlockH
        lda MonsterX,x
        clc
        adc #MON_CENTER_X
        sta Tmp
        lda GirlX
        cmp Tmp
        lda #0
        bcs H5BlockSet
        lda #1
H5BlockSet
        sta ChaseDir,x
        rts
H5Sweep
        lda GirlX,x
        sta NewX
        clc
        adc OldLen,x
        lsr
        sta GirlX,x
        txa
        pha
        jsr ToH5Collision
        bcc H5NoSweepHit
        inc GRFlags
        inc GRFlags
H5NoSweepHit
        pla
        tax
        lda NewX
        sta GirlX,x
        rts
; Only known-valid swept girl or live monster rectangles, never axe/door.
H5Rect
        lda Length
        ora Length+1
        bne H5RectNonempty
        clc
        rts
H5RectNonempty
        lda RectX
        lsr
        lsr
        sta RectLo
        lda RectX
        clc
        adc RectW
        lsr
        lsr
        sta RectHi
        lda RectY
        lsr
        lsr
        lsr
        sta RectTop
        lda RectY
        clc
        adc RectH
        cmp #100
        bcc H5RectYOK
        lda #99
H5RectYOK
        lsr
        lsr
        lsr
        sta RectBottom
        ldy RectTop
        ; Fully grown rows in both owner prefixes across the entire query.
        ; Compute lower endpoint and upper endpoint. No partial-row/limit tests
        ; needed inside exact full-window scan. X/Y are actual table indexes.
        lda RectBottom
        ora Base
        cmp Limit
        bcs H5RectRow
        tya
        ora Base+1
        cmp Limit+1
        bcc H5RectRow
        beq H5RectRow
        tax
        lda RectBottom
        ora Base+1
        sta QY
        tya
        ora Base
        tay
H5FullWindow
        lda RectHi
        cmp H5FullLo,x
        bcc H5FullUpper
        lda H5FullHi,x
        cmp RectLo
        bcs H5FullHitLower
H5FullUpper
        lda RectHi
        cmp H5FullLo,y
        bcc H5FullNext
        lda H5FullHi,y
        cmp RectLo
        bcs H5FullHitUpper
H5FullNext
        cpx QY
        bcs H5FullMiss
        inx
        iny
        bne H5FullWindow
H5FullMiss
        ldy RectBottom
        sty QY
        clc
        rts
H5FullHitLower
        txa
        and #15
        tay
        ldx #1
        bne H5RectHit
H5FullHitUpper
        tya
        and #15
        tay
        ldx #0
        beq H5RectHit
H5RectRow
        tya
        ora Base+1
        cmp Limit+1
        bcc H5RectUpper
        beq H5RectLowerPartial
        tax
        lda RectHi
        cmp H5FullLo,x
        bcc H5RectUpper
        lda H5FullHi,x
        cmp RectLo
        bcc H5RectUpper
H5RectHitLower
        ldx #1
        bne H5RectHit
H5RectUpper
        tya
        ora Base
        cmp Limit
        beq H5RectUpperPartial
        bcs H5RectNextRow
        tax
        lda RectHi
        cmp H5FullLo,x
        bcc H5RectNextRow
        lda H5FullHi,x
        cmp RectLo
        bcc H5RectNextRow
H5RectHitUpper
        ldx #0
H5RectHit
        sty QY
        stx HitOwner
        sec
        rts
H5RectNextRow
        cpy RectBottom
        iny
        bcc H5RectRow
        dey
        sty QY
        clc
        rts
H5RectLowerPartial
        ldx Partial+1
        beq H5RectUpper
        lda RectHi
        cmp H5SpanLo,x
        bcc H5RectUpper
        lda H5SpanHi,x
        cmp RectLo
        bcc H5RectUpper
        bcs H5RectHitLower
H5RectUpperPartial
        ldx Partial
        beq H5RectNextRow
        lda RectHi
        cmp H5SpanLo,x
        bcc H5RectNextRow
        lda H5SpanHi,x
        cmp RectLo
        bcc H5RectNextRow
        bcs H5RectHitUpper
H5AimTable
        byte 255,2,3,255,0,4,5,0,1,6,7,1,255,2,3,255
H5DYHigh
        byte 0,1,254,0,0,0,255,0,0,0,255,0,0,1,254,0
        byte 0,0,255,0,0,0,255,0,0,0,255,0,0,0,255,0
H5DYLow
        byte 0,64,192,0,0,226,30,0,0,226,30,0,0,64,192,0
        byte 0,2,254,0,0,1,255,0,0,1,255,0,0,2,254,0
H5DXHigh
        byte 0,0,0,0,1,0,0,1,254,255,255,254,0,0,0,0
        byte 0,0,0,0,0,0,0,0,255,255,255,255,0,0,0,0
H5DXLow
        byte 0,0,0,0,64,226,226,64,192,30,30,192,0,0,0,0
        byte 0,0,0,0,2,1,1,2,254,255,255,254,0,0,0,0
H5DY
        byte 0,0,1,255,1,255,1,255
H5DX
        byte 1,255,0,0,1,1,255,255
TitleL1
        byte 234,74,78,74,74,13,9,9,9,13,26,18,25,18,26,6,6,2,0,214,150,148
TitleL2
        byte 51,145,147,145,179,200,84,220,148,213,205,85,204,69,197,203,73,219,0,179,49,35
        align 256
H5FullLo
        byte 13,13,4,4,4,4,13,22,22,19,10,255,255,255,255,255
        byte 13,13,13,13,13,22,22,17,8,8,2,255,255,255,255,255
        byte 13,13,13,4,4,4,4,8,17,17,17,255,255,255,255,255
        byte 13,13,13,16,16,16,7,7,2,2,2,255,255,255,255,255
        byte 13,13,4,4,2,2,2,2,11,17,23,255,255,255,255,255
        byte 13,13,13,22,22,13,4,2,2,2,2,255,255,255,255,255
        byte 13,13,5,5,5,5,12,21,21,17,8,255,255,255,255,255
        byte 13,13,4,4,4,4,4,13,22,22,13,255,255,255,255,255
        byte 255,255,16,7,2,2,2,2,4,4,13,13,13,255,255,255
        byte 255,255,2,5,5,14,23,23,17,14,13,13,13,255,255,255
        byte 255,255,23,14,14,14,5,5,5,5,5,13,13,255,255,255
        byte 255,255,2,2,3,3,2,2,2,2,4,13,13,255,255,255
        byte 255,255,14,23,23,23,15,7,7,7,7,13,13,255,255,255
        byte 255,255,2,2,2,2,5,13,22,22,13,13,13,255,255,255
        byte 255,255,13,22,22,13,13,4,4,4,4,13,13,255,255,255
        byte 255,255,2,8,15,15,13,4,4,4,4,13,13,255,255,255
H5FullHi
        byte 13,13,13,4,4,13,22,22,22,22,19,0,0,0,0,0
        byte 13,13,13,13,22,22,22,22,17,8,8,0,0,0,0,0
        byte 13,13,13,13,4,4,8,17,17,17,23,0,0,0,0,0
        byte 13,13,16,16,16,16,16,7,7,2,2,0,0,0,0,0
        byte 13,13,13,4,4,2,2,11,17,23,23,0,0,0,0,0
        byte 13,13,22,22,22,22,13,4,2,2,11,0,0,0,0,0
        byte 13,13,13,5,5,12,21,21,21,21,17,0,0,0,0,0
        byte 13,13,13,4,4,4,13,22,22,22,22,0,0,0,0,0
        byte 0,0,23,16,7,2,2,4,4,13,13,13,13,0,0,0
        byte 0,0,5,5,14,23,23,23,23,17,14,13,13,0,0,0
        byte 0,0,23,23,14,14,14,5,5,5,13,13,13,0,0,0
        byte 0,0,2,3,3,3,3,2,2,4,13,13,13,0,0,0
        byte 0,0,23,23,23,23,23,15,7,7,13,13,13,0,0,0
        byte 0,0,11,2,2,5,13,22,22,22,22,13,13,0,0,0
        byte 0,0,22,22,22,22,13,13,4,4,13,13,13,0,0,0
        byte 0,0,8,15,15,15,15,13,4,4,13,13,13,0,0,0
H5BoundLo
        byte 4,4,4,4,4,4,13,19,10,10,10,255,255,255,255,255
        byte 13,13,13,13,13,17,8,8,2,2,2,255,255,255,255,255
        byte 13,4,4,4,4,4,4,8,17,17,17,255,255,255,255,255
        byte 13,13,13,16,7,7,2,2,2,2,2,255,255,255,255,255
        byte 4,4,2,2,2,2,2,2,11,17,23,255,255,255,255,255
        byte 13,13,13,13,4,2,2,2,2,2,2,255,255,255,255,255
        byte 5,5,5,5,5,5,12,17,8,8,8,255,255,255,255,255
        byte 4,4,4,4,4,4,4,13,13,13,13,255,255,255,255,255
        byte 16,7,2,2,2,2,2,2,4,4,13,13,13,255,255,255
        byte 2,2,2,5,5,14,17,14,13,13,13,13,13,255,255,255
        byte 23,14,14,14,5,5,5,5,5,5,5,13,13,255,255,255
        byte 2,2,2,2,2,2,2,2,2,2,4,13,13,255,255,255
        byte 14,14,14,23,15,7,7,7,7,7,7,13,13,255,255,255
        byte 2,2,2,2,2,2,5,13,13,13,13,13,13,255,255,255
        byte 13,13,13,13,13,4,4,4,4,4,4,13,13,255,255,255
        byte 2,2,2,8,13,4,4,4,4,4,4,13,13,255,255,255
H5BoundHi
        byte 13,13,13,13,22,22,22,22,22,22,19,0,0,0,0,0
        byte 13,13,22,22,22,22,22,22,17,8,8,0,0,0,0,0
        byte 13,13,13,13,8,17,17,17,23,23,23,0,0,0,0,0
        byte 16,16,16,16,16,16,16,7,7,2,2,0,0,0,0,0
        byte 13,13,13,4,4,11,17,23,23,23,23,0,0,0,0,0
        byte 22,22,22,22,22,22,13,4,11,11,11,0,0,0,0,0
        byte 13,13,13,12,21,21,21,21,21,21,17,0,0,0,0,0
        byte 13,13,13,4,13,22,22,22,22,22,22,0,0,0,0,0
        byte 23,23,23,16,7,4,4,13,13,13,13,13,13,0,0,0
        byte 5,5,14,23,23,23,23,23,23,17,14,13,13,0,0,0
        byte 23,23,23,23,14,14,14,5,13,13,13,13,13,0,0,0
        byte 2,3,3,3,3,3,3,4,13,13,13,13,13,0,0,0
        byte 23,23,23,23,23,23,23,15,13,13,13,13,13,0,0,0
        byte 11,11,11,5,13,22,22,22,22,22,22,13,13,0,0,0
        byte 22,22,22,22,22,22,13,13,13,13,13,13,13,0,0,0
        byte 8,15,15,15,15,15,15,13,13,13,13,13,13,0,0,0
        align 256
H5SpanLo
        byte 255,2,2,2,2,2,2,2,2,2,2,3,3,3,3,3
        byte 4,4,4,4,4,4,4,4,4,4,5,5,5,5,5,5
        byte 5,5,5,5,6,6,6,6,7,7,7,7,7,7,7,7
        byte 7,7,8,8,8,8,8,8,8,8,8,8,9,9,9,9
        byte 9,10,10,10,10,10,10,11,11,11,11,11,11,11,11,12
        byte 12,12,12,12,12,12,12,12,12,13,13,13,13,13,13,13
        byte 13,13,13,14,14,14,14,14,14,14,14,14,14,15,15,15
        byte 15,15,15,15,15,15,16,16,16,16,16,16,16,16,17,17
        byte 17,17,17,17,17,18,18,18,18,19,19,19,19,20,20,20
        byte 21,21,21,22,22,23
; Existing alignment padding before H5SpanHi. No permanent RAM.
KBChoose
        ldy #0
        lda MonsterX,x
        sec
        sbc GirlX
        clc
        adc #MON_CENTER_X
        bpl KBAbsX
        eor #255
        clc
        adc #1
        iny
KBAbsX
        sta Tmp
        lda MonsterY,x
        sec
        sbc GirlY
        clc
        adc #MON_CENTER_Y
        bpl KBAbsY
        eor #255
        clc
        adc #1
        iny
        iny
KBAbsY
        sta Tmp2
        sty Ptr
        ldy Aim
        lda Tmp
        ora Tmp2
        beq KBKeepLocal
        lda Ptr
        eor KBSign,y
        and KBMask,y
        bne KBRadialLocal
        cpy #4
        bcs KBKeepLocal
        cpy #2
        bcs KBVerticalAim
        lda Tmp
        cmp Tmp2
        bcs KBKeepLocal
        bcc KBRadialLocal
KBVerticalAim
        lda Tmp2
        cmp Tmp
        bcs KBKeepLocal
KBRadialLocal
        jmp KBRadial
KBKeepLocal
        jmp KBKeep
TitleFinish
        sta $02
        lda #2
        sta $01
        lda #35
        sta $0296
        jmp ToGame
        align 256
H5SpanHi
        byte 0,2,3,4,5,6,7,8,9,10,11,3,4,5,7,8
        byte 4,5,6,7,8,9,10,11,12,13,5,6,7,8,9,10
        byte 11,12,13,14,7,8,13,14,7,8,9,10,11,12,13,14
        byte 15,16,8,9,10,11,12,13,14,15,16,17,13,14,15,16
        byte 17,13,14,15,16,17,19,11,12,13,14,15,16,17,19,12
        byte 13,14,15,16,17,18,19,20,21,13,14,15,16,17,18,19
        byte 20,21,22,14,15,16,17,18,19,20,21,22,23,15,16,17
        byte 18,19,20,21,22,23,16,17,18,19,20,21,22,23,17,18
        byte 19,20,21,22,23,19,21,22,23,19,21,22,23,21,22,23
        byte 21,22,23,22,23,23
