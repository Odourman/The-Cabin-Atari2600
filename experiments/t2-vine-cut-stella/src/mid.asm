        processor 6502
; Banks 1 and 3: room rows 37..154. Bank 1 holds monster/tip sprites, bank 3 the axe sprites.
        include "diag_ram.inc"
        org $F000
MidKernel
        include "raster_mid.inc"
        include "sprites.inc"
CodeEnd
        if * > $FF80
        err
        endif
        include "stubs.inc"
