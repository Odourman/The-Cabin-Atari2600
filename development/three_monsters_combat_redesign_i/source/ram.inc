; All values in RIOT, shared by banks. Stack $F5..$FF reserved. C3 records are outside round clear.
Base = $80
Length = $82
Limit = $84
Partial = $86
Timer = $88
Safe = $8A
GirlX = $8C
GirlY = $8D
MonX = $8E
MonY = $8F
MonDir = $90
Captured = $91
Edges = $92
PrevFire = $A1
Cool = $94 ; frozen legacy address, no cooldown
HitMask = Cool ; bits 0/1 monsters, 6/7 plants; persistent per hold
Rand = $95
Tick = $96
Aim = $97
Cuts = $98
Switches = $99
Growth = $9A
HitOwner = $9B
HitIndex = $9C
QX = $9D
QY = $9E
Owner = $9F
TipCol = $A0
OldLen = $B6
OldBase = $BB
Tmp = $A2
Tmp2 = $A3
Ptr = $A4
Candidate = $A6
LoX = $A7
HiX = $A8
LoY = $A9
HiY = $AA
Probe = $AB
Dir = $AC
MonHits = $AD
RowIdx = $AE
CodeA = $B0
CodeB = $B1
M0 = $B2
N0 = $B7
MonsterPtr = $E0 ; render-only alias of ObjectX/Y after positioning
RowCount = $BE
SaveY = $BF
InitFlag = $C0
Dead = $C1
MinBin = $C2
SecBin = $C3
FrameCnt = $C4
; Seven contiguous 3-slot monster fields; only DoorOpen is indexed by physical door.
HP = $C5
MonsterX = $C8
MonsterY = $CB
Speed = $CE
SpeedAcc = $D1
Stun = $D4
ChaseDir = $D7
DoorTimer = $DA ; slot 2 stores its originating door while alive, countdown otherwise
DoorOpen = $DD ; exactly two physical doors
XFrac = $98
YFrac = $9A
Facing = $A0
Walk = $BE ; read before ObjectMask; render overwrites only after pose selection
Swing = $B9 ; cleared by Game, consumed before PrepRows writes Mix2
SndA = $BF
SndB = $DF
ObjectX = $E0
ObjectY = $E1
ObjectType = $E2
GirlPose = $E3
GirlPtr = $9B ; HitOwner/ObjectTint after Logic and ink setup
HudInk = $E6
RectX = $E7
RectY = $E8
RectW = $E9
RectH = $EA
Actor = $EB
NewX = $EC
NewY = $ED
Input = $EE
SkipGrow = $EF
BestNormalMin = $F0
BestNormalSec = $F1
BestExpertMin = $F2
BestExpertSec = $F3
RunMode = $F4 ; bit 6 last live difficulty, bit 7 mixed-mode run
RamEnd = $F5
; aliases: phase-local scratch in original P2, not persistent actors.
WallIndex = SaveY
HudDigit = $A7
RenderTmp = $AD
RectLo = LoX
RectHi = HiX
RectTop = LoY
RectBottom = HiY


; Render-only aliases. TopBand after HUD until ToGame; no persistent state.
TipRows = $A2
TipLast = $9B
TipZero = $9C
TipUpper = $E7
TipLower = $EB

ObjectFlip = $9E ; QY used by bank3 rectangle service only before SelectRender

; P7 render-only mask; RowCount was obsolete in F4's wall-index kernel.
ObjectMask = $BE

; MAIN XII lifetime: persistent across phases; former tip/capture slots.
VineDamage = $8A
MonsterDrag = $91
VineHits = $A0
MonsterHits = $A1
ObjectTint = $9C

; Phase overlay: joystick index during Game, P1 ink during visible bands.
JoyIndex = $9D
RenderInk = $9D
RootUpper = $E3
RootLower = $E4

; R5: formerly unused Dir ($AC), attack aim retained for the whole displayed swing.
SwingAim = $99 ; formerly diagnostic Switches counter

; Repair renderer. Only live from PrepRows (after HUD) until BottomBand.
Mix0 = $A2 ; nine rows: left PF1 with brown wall + rank
Mix1 = $AB ; nine left PF2 masks
Mix2 = $B4 ; nine right PF0 masks; low nibble encodes right wall
Mix3 = $E5 ; nine right PF1 masks
PrepA = $E3
PrepB = $E4
PrepIndex = $9F
PrepWall = $EF
PrepFlag = $9F
RenderMask = $E2
RightWallNow = $E3
RowEnd = $E4

DoorBladeLeft = $BD ; render-only precomputed hinge mask

FinalGirlRow = $BE ; ObjectMask consumed before render; bank-0 row99 prefetch

; Monster-size configuration (no RAM allocation).
        include "monster_size_config.inc"

; GR6: temporary between Game and SelectRender, dead before PrepRows.
GRFlags = $B8

; VBL1: old MonX/MonY diagnostic writes removed; existing persistent slots.
SectionDamage = MonX ; low nibble outer, high nibble middle, per owner
InnerDamage = VineDamage ; per owner

; Existing H5Return2 resumes at this asserted title-only bank 2 entry.
BANK2_TITLE_START = $F9E5
