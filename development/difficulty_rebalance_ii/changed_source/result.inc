; C3 bank3 standalone result kernel. Record bytes $F0-$F4 survive GAME RESET.
; Only dead/result display uses this overlay; all live data stays untouched.
MenuLeft = $A2 ; 10 rows of packed minute digits
MenuRight = $AC ; 10 rows of packed second digits
MenuD0 = $B6
MenuD1 = $B7
MenuD2 = $B8
MenuD3 = $B9
MenuIndex = $BA
MenuStop = $BB
MenuSec = $BC
MenuTmp = $BD
SaveBest
        bit RunMode
        ldx #0
        bvc BestCompare
        ldx #2
BestCompare
        lda MinBin
        cmp BestNormalMin,x
        bcc BestDone
        bne BestStore
        lda BestNormalSec,x
        cmp SecBin
        bcs BestDone
BestStore
        lda MinBin
        sta BestNormalMin,x
        lda SecBin
        sta BestNormalSec,x
BestDone
        rts
ResultScreen
        lda #0
        sta $09
        sta $0A
        sta $0D
        sta $0E
        sta $0F
        sta $1B
        sta $1C
        sta $1D
        sta $1E
        sta $1F
        sta $25
        sta $26
        sta $27
        sta $04
        sta $05
        sta $2B
        bit InitFlag
        bmi ResultWaitBlank
        tax
        lda MinBin
        ldy SecBin
        jsr ResultTime
        ldx #0
        bit RunMode
        bvc ResultBestMode
        ldx #2
ResultBestMode
        lda BestNormalMin,x
        ldy BestNormalSec,x
        ldx #5
        jsr ResultTime
ResultWaitBlank
        lda $0285
        bpl ResultWaitBlank
        sta $02
        lda #0
        sta $01
        lda #$38
        sta $08
        bit InitFlag
        bpl ResultLiveScore
        jmp TitleBankEnter
ResultLiveScore
        ldx #8
        jsr ResultBlank
        ldx #0
        lda #5
        jsr ResultStatic
        ldx #5
        jsr ResultBlank
        lda #$2A
        sta $08
        ldx #5
        lda #10
        jsr ResultStatic
        ldx #2
        jsr ResultBlank
        lda #$0E
        sta $08
        ldx #0
        lda #5
        jsr ResultDigits
        ldx #6
        jsr ResultBlank
        lda #$2A
        sta $08
        ldx #10
        lda #15
        jsr ResultStatic
        ldx #2
        jsr ResultBlank
        lda #$1E
        sta $08
        ldx #5
        lda #10
        jsr ResultDigits
        ldx #13
        jsr ResultBlank
ResultFinish
        sta $02
        lda #2
        sta $01
        lda #35
        sta $0296
        jmp Game
; Four digit offsets (glyph rows contiguous, 5 bytes per digit).
ResultTime
        stx MenuIndex
        sty MenuSec
        jsr ResultDivideFast
        jsr ResultOffsetLeft
        lda MenuSec
        jsr ResultDivideFast
        jsr ResultOffsetRight
        lda #5
        sta MenuStop
ResultPrepareRow
        ldx MenuD1
        ldy MenuD0
        jsr ResultPackPair
        ldy MenuIndex
        sta MenuLeft,y
        ldx MenuD2
        ldy MenuD3
        jsr ResultPackPair
        ldy MenuIndex
        sta MenuRight,y
        inc MenuD0
        inc MenuD1
        inc MenuD2
        inc MenuD3
        inc MenuIndex
        dec MenuStop
        bne ResultPrepareRow
        rts
ResultDivideLoop
        cmp #10
        bcc ResultDivideDone
        sbc #10
        tay
        txa
        adc #4
        tax
        tya
        bne ResultDivideLoop
ResultDivideDone
        sta MenuTmp
        asl
        asl
        adc MenuTmp
        tay
        rts
; CAL8: only a due arrival invokes this tail dispatch. X remains the spawning slot.
; Other live slot has timer=0, which must remain untouched. Otherwise clamp only
; if the next arrival would be too near. Phase-dependent floors remove 30-frame
; directional bias: left->right = 32*(N-1)+1; right->left = 32*(N-1)+31.
        ds $F85E-*,$EA
AntiSyncEnter
        txa
        eor #1
        tay
        lda DoorTimer,y
        beq AntiSyncDone
        jmp LabAnti
BonusValues
        byte 18,17,16,15,14,12,11,0
AntiSyncDone
        jmp SpawnRearm
AntiSyncFloor
        byte 3,4
H5Gate
        lda HP
        beq H5Slot0Empty
        lda HP+1
        beq H5Slot1Empty
        jsr ToH5Dual
        sec
        ror GRFlags
        jmp WaitOver
H5Slot0Empty
        jsr MoveGirl
        ldx #0
        stx Actor
        jsr MonsterEmpty
        inc Actor
        jsr MonsterStep
        sec
        ror GRFlags
        jmp WaitOver
H5Slot1Empty
        jsr MoveGirl
        ldx #0
        stx Actor
        jsr MonsterAlive
        inc Actor
        ldx #1
        bit Actor
        jsr MonsterEmpty
        sec
        ror GRFlags
        jmp WaitOver
 ; LAB II: state dependent pressure, evaluated before EnterMonster changes doors.
PFinishIndex
        tya
        ldy Tmp
        adc PRowOffset,y
        tay
PDecode
        lda PressureTable,y
        lsr
        lsr
        lsr
        lsr
        and Rand
        sta Tmp
        lda PressureTable,y
        and #15
        sec
        adc Tmp
        sta DoorTimer,x
        jmp Contact
PBonus
        jsr PClampMinute
        adc BonusValues,y
        rts
        ds $F8DD-*,$EA
LabAnti
        lda DoorOpen
        and DoorOpen+1
        beq LabAntiOriginal
        lda LabAntiFloor,y
        bne LabAntiCompare
LabAntiOriginal
        lda AntiSyncFloor,y
LabAntiCompare
        cmp DoorTimer,y
        bcc LabAntiDone
        beq LabAntiDone
        sta DoorTimer,y
LabAntiDone
        jmp AntiSyncDone
LabAntiFloor
        byte 1,2
PAfterSound
        jsr PClampMinute
        jmp PFinishIndex
        if * > $F900
        err
        endif
        align 256
ResultBlank
        lda #0
ResultBlankLine
        sta $02
        sta $0D
        sta $0E
        sta $0F
        dex
        bne ResultBlankLine
        rts
ResultStatic
        sta MenuStop
        ldy #6
ResultStaticLine
        sta $02
        lda MenuL0,x
        sta $0D
        lda MenuL1,x
        sta $0E
        lda MenuL2,x
        sta $0F
        repeat 7
        nop
        repend
        lda MenuR0,x
        sta $0D
        lda MenuR1,x
        sta $0E
        lda MenuR2,x
        sta $0F
        dey
        bne ResultStaticLine
        inx
        ldy #6
        cpx MenuStop
        bne ResultStaticLine
        jmp ResultClearLine
ResultDigits
        sta MenuStop
        ldy #6
ResultDigitLine
        sta $02
        lda #0
        sta $0D
        sta $0E
        lda MenuLeft,x
        sta $0F
        repeat 9
        nop
        repend
        lda MenuColon,x
        sta $0D
        lda MenuRight,x
        sta $0E
        lda #0
        sta $0F
        dey
        bne ResultDigitLine
        inx
        ldy #6
        cpx MenuStop
        bne ResultDigitLine
ResultClearLine
        sta $02
        lda #0
        sta $0D
        sta $0E
        sta $0F
        rts
; H5B-C1: use only existing bank-3 alignment padding; no RAM/stack/bank changes.
; Raw draw threshold = min(32*min(minute,14),252), equivalent to min(Tmp,63)
; after the original two LSRs. Tmp stays 8*min(minute,14). SpeedBase includes 148.
; Table setup/raw compare/speed sum save 14 cycles; two JMPs cost six.
; All three bias routes are padded to the original audio-write/return cycle.
C1EnterBias
        tya
        sta HP,x
        ldy MinBin
        cpy #14
        bcc C1MinuteReady
        ldy #14
C1MinuteReady
        lda C1Bias,y
        sta Tmp
        jsr NextRand
        cmp C1Threshold,y
        bcs C1NoBias
        lda HP,x
        cmp #5
        bcs C1BiasDone
        inc HP,x
C1BiasDone
        nop
        nop
        nop
        nop
C1Common
        lda HP,x
        nop ; former diagnostic store, preserve four cycles
        nop
        jsr NextRand
        and #31
        clc
        adc C1SpeedBase,y
        jmp C1SpeedMode ; rejoin before the original difficulty-switch read
C1NoBias
        cpy #8
        bcc C1EarlyNoBias
        ; Four late states formerly executed INC HP,x. Keep its elapsed time.
        nop
        nop
        nop
        nop
        nop
        nop
        nop
C1EarlyNoBias
        jmp C1Common
C1Bias
        byte 0,8,16,24,32,40,48,56,64,72,80,88,96,104,112
C1Threshold
        byte 0,32,64,96,128,160,192,224,252,252,252,252,252,252,252
C1SpeedBase
        byte 48,64,80,100,120,140,160,160,160,160,160,160,160,160,160
C1End
PFirst
        byte 4,3
PMask
        byte 3,3
PSecond
        byte 11,8
PClampMinute
        ldy MinBin
        cpy #7
        bcc PClampReady
        ldy #6
PClampReady
        clc
        rts
        if C1End > $FA00
        err
        endif
        align 256
        include "result_data.inc"
ResultEnd
