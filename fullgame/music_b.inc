; B: sparse D-minor pulse. No persistent RAM, no RNG, no kernel changes.
; Called at live GameEnd only, after all effects and contact. Original
; UpdateSound and InitGame unchanged. Swing covers the last dry hit frame.
MusicTail
        lda Dead
        ora Swing
        ora SndA
        bne BassDone
        ldx SecBin
        lda MinBin
        beq BassFirstMinute
        cmp #2
        bcc BassTier2
        cmp #4
        bcc BassTier3
        cmp #8
        bcc BassTier4
        lda BassPhase5,x
        ldy #28
        bne BassPhase
BassFirstMinute
        cpx #30
        bcs BassTier1
        lda BassPhase0,x
        ldy #72
        bne BassPhase
BassTier1
        lda BassPhase1,x
        ldy #60
        bne BassPhase
BassTier2
        lda BassPhase2,x
        ldy #48
        bne BassPhase
BassTier3
        lda BassPhase3,x
        ldy #40
        bne BassPhase
BassTier4
        lda BassPhase4,x
        ldy #33
BassPhase
        sty Tmp ; Game-only scratch, overwritten during Logic
        clc
        adc FrameCnt
        cmp Tmp
        bcc BassPhaseReady
        sbc Tmp
        cmp Tmp
        bcc BassPhaseReady
        sbc Tmp
BassPhaseReady
        cmp #9
        bcs BassDone
        lda SecBin
        and #3
        tax
        lda BassCtrl,x
        sta $15
        lda BassFreq,x
        sta $17
        lda #2
        sta $19
BassDone
        jmp WaitOver
; AUDC 6 divide-31 waveform, AUDC 12 divide-3 pure tone.
; Nominal 31.4 kHz clock: D3 144.70 Hz, F3 174.44 Hz, A3 218.06 Hz.
BassCtrl
        byte 6,12,12,6
BassFreq
        byte 6,29,23,6
BassPhase0
        byte 0,60,48,36,24,12,0,60,48,36,24,12,0,60,48
        byte 36,24,12,0,60,48,36,24,12,0,60,48,36,24,12
        byte 0,60,48,36,24,12,0,60,48,36,24,12,0,60,48
        byte 36,24,12,0,60,48,36,24,12,0,60,48,36,24,12
BassPhase1
        byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
        byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
BassPhase2
        byte 0,12,24,36,0,12,24,36,0,12,24,36,0,12,24
        byte 36,0,12,24,36,0,12,24,36,0,12,24,36,0,12
        byte 24,36,0,12,24,36,0,12,24,36,0,12,24,36,0
        byte 12,24,36,0,12,24,36,0,12,24,36,0,12,24,36
BassPhase3
        byte 0,20,0,20,0,20,0,20,0,20,0,20,0,20,0
        byte 20,0,20,0,20,0,20,0,20,0,20,0,20,0,20
        byte 0,20,0,20,0,20,0,20,0,20,0,20,0,20,0
        byte 20,0,20,0,20,0,20,0,20,0,20,0,20,0,20
BassPhase4
        byte 0,27,21,15,9,3,30,24,18,12,6,0,27,21,15
        byte 9,3,30,24,18,12,6,0,27,21,15,9,3,30,24
        byte 18,12,6,0,27,21,15,9,3,30,24,18,12,6,0
        byte 27,21,15,9,3,30,24,18,12,6,0,27,21,15,9
BassPhase5
        byte 0,4,8,12,16,20,24,0,4,8,12,16,20,24,0
        byte 4,8,12,16,20,24,0,4,8,12,16,20,24,0,4
        byte 8,12,16,20,24,0,4,8,12,16,20,24,0,4,8
        byte 12,16,20,24,0,4,8,12,16,20,24,0,4,8,12
MusicBankEnd
