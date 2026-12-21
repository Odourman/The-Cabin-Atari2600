
; Exact B v3. Candidate = shared phase/walk/facing context. Ptr+1 = slot.
; Tmp/Tmp2 = normalized dx and dy+18. No other scratch or persistent writes.
H5CLService
        lda Tick
        and #24
        lsr
        cmp #12
        bne H5CLBPhase
        lda #4
H5CLBPhase
        ldy Walk
        beq H5CLBIdle
        ora #2
H5CLBIdle
        sta Candidate
        lda Facing
        lsr
        lsr
        lsr
        ora Candidate
        sta Candidate
        ldx #2
H5CLBodyLoop
        lda HP,x
        beq H5CLBodyNext
        lda MonsterX,x
        sec
        sbc GirlX
        clc
        adc #12
        cmp #15
        bcs H5CLBodyNext
        sta Tmp
        lda MonsterY,x
        sec
        sbc GirlY
        clc
        adc #18
        cmp #30
        bcs H5CLBodyNext
        sta Tmp2
        lda Candidate
        ldy ChaseDir,x
        cpy #1
        bne H5CLNoReflect
        eor #1
        sta Ptr
        lda #14
        sec
        sbc Tmp
        sta Tmp
        jmp H5CLBRun
H5CLNoReflect
        sta Ptr
H5CLBRun
        stx Ptr+1
        ldy MonsterY,x
        jmp H5CLCheck
H5CLBodyNext
        dex
        bpl H5CLBodyLoop
        clc
        jmp H5Return2
H5CLBReturnHit
        ldx Ptr+1
        sec
        jmp H5Return2
H5CLCheck
        ldx CLClassY,y
        lda CLClassOff,x
        clc
        adc Tmp2
        cpx #8
        bcs H5CLMapHigh
        tax
        lda CLMap0,x
        jmp H5CLVector
H5CLMapHigh
        tax
        lda CLMap1,x
H5CLVector
        clc
        adc Ptr
        tay
        ldx Ptr
        cpx #4
        bcc H5CLPose0
        cpx #8
        bcc H5CLPose1
        lda CLVec2-8,y
        jmp H5CLMask
H5CLPose1
        lda CLVec1-4,y
        jmp H5CLMask
H5CLPose0
        lda CLVec0,y
H5CLMask
        tax
        ldy Tmp
        cpy #8
        bcs H5CLHigh
        lda CLDictLo,x
        bcc H5CLTest
H5CLHigh
        lda CLDictHi,x
H5CLTest
        and CLBitMask,y
        bne H5CLBReturnHit
        ldx Ptr+1
        jmp H5CLBodyNext