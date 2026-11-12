; $a7..$a8 owner 0; $a9..$aa owner 1.
; Y is an eligible cell index. Call Lookup only after union occupancy check.
; Output A=0 or 1 for unique owner, 2 for ambiguous, FF for no candidates.
    processor 6502
    org $8000
Lookup:
    ldx $8100,y
    lda $8200,y
    and $a7,x
    beq TryRankOne
    lda $8200,y
    and $a9,x
    bne Ambiguous
    lda #0
    rts
TryRankOne:
    lda $8200,y
    and $a9,x
    beq Absent
    lda #1
    rts
Ambiguous:
    lda #2
    rts
Absent:
    lda #$ff
    rts
; Growth entry points assume the existing growth legality check passed.
GrowZero:
    ldx $8100,y
    lda $8200,y
    ora $a7,x
    sta $a7,x
    rts
GrowOne:
    ldx $8100,y
    lda $8200,y
    ora $a9,x
    sta $a9,x
    rts
End:
