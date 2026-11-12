# Fysisk RIOT- och livstidsplan — endast diagnostiskt bygge

Standard-F6 ger ingen kassett-RAM. Totalt 128 fysiska RIOT-byte. Det diagnostiska datakuvertet är `$80..$EB` (108 byte inklusive hål); `$EC..$FF` (20 byte) är enbart stack, speglad från `$1EC..$1FF`. SEI är aktivt. Ingen rekursion eller mjukvaru-IRQ.

| Adress | Faktisk användning i diagnosen |
|---|---|
| $80..$87 | P0:s 8.8-position och föregående positioner, endast rörelse/pose |
| $88..$89 | Facing, rå joystickriktning |
| $8A..$8B | GirlPtr under raster; fixturpekare endast under blank overscan; skrivs ovillkorligt vid nästa PoseReady före raster |
| $8C..$8E | gångtick, Dead (alltid 0 i diagnosen), historiskt Tick-utrymme |
| $8F | fixturindex, ersätter oanvänd AttackDir |
| $90 | DiagCommand, ersätter oanvänd stridscooldown |
| $91..$93 | SELECT-kant, FIRE-kant, oanvänt SwingHit-utrymme |
| $94..$9A | ObjectPtr, ObjectX, ObjectOfs, RenderPhase, KernelVec |
| $9B..$9C | Temp/Temp2, transient under blank logik |
| $9D | V3 logikscratch, sedan P1-färg från PrepareRaster till raster; historiska AxeX används inte |
| $9E..$9F | oanvänt AxeY/Rand-utrymme |
| $A0 | Temp3 |
| $A1..$A8 | två statiska probers X/Y, synlighetsbyte HP och riktningar |
| $A9..$AC | oanvända platser; gamla Captured/EscapeCount/Grace/KnockM-symboler pekar här men används inte av diagnostiken |
| $AD..$AE | två färska MonsterBlock, ersätter oanvända Speed-byte |
| $AF | GirlBlock, ersätter oanvänd SpeedAcc |
| $B0..$B2 | V0/V1/V2, ersätter oanvänd SpeedAcc/Stun |
| $B3..$BB | historiska stängda dörrars PF-data |
| $BC..$BF | HUD fixtur/mask, oanvänt FrameCnt, HudColor |
| $C0..$C1 | oanvänt ljudutrymme |
| $C2..$C5 | båda logiska spetsarnas kolumn/rad; tom rad=$FF |
| $C6..$C7 | oanvänd historisk VineDir |
| $C8..$C9 | oberoende återspelnings-/paustimer per ranka |
| $CA..$CB | aktuell längd per ranka, alias gamla VineRun |
| $CC..$CD | diagnostiska träffcellsköer, töms efter transaktion |
| $CE..$EB | EN 30-byte PF-formaterad unionbitmap |
| $EC..$FF | exklusiv stackreserv, 20 byte |

Detta är **inte** T2W:s föreslagna fyra fasöverlagringar och inte en RAM-plan för fullspelet. Strid, fångst, ljud och dörrtimers exekveras inte, därför är deras byte här ersatta, inte samtidigt levande. Den genererade gamla `ram.inc` finns för historisk spårbarhet men ingen av de tre bankkällorna inkluderar den; alla använder `diag_ram.inc`.

V0/V1/V2 och V3-logikscratch är döda när bildfasen börjar. V3 får därefter alltid ny färg vid PrepareRaster innan rasterläsning. Den tillfälliga GirlPtr-fixturpekaren är död när overscan avslutas, och PoseReady väljer alltid en giltig spritesida före den första rasterläsningen. Indexerade karta- och fixturåtkomster provades med faktisk assembler; py65-harnessen avvisar direkta dataskrivningar i stackreserven och stackskrivningar under $EC.

Statiskt maximalt JSR-djup: AfterRender→Combat (2 byte), bank-2 VineLogic→DiagnosticTransaction (4), transaktion→LoadFixture/AtomicCut/AdvanceGrowth (6), dessa→SetCell/ClearCell/FindNeighbour (8), cellrutin→CellAddress eller FindNeighbour→TestCell (10). Bankbyten är JMP, inte extra JSR. Returnerade hjälpanrop ligger inte samtidigt på stacken. Max observerat är 10 byte i Stella och 8 i den direktanropade py65-fixturen (som saknar Combat-anroparens extra två). De sista tio byte under stackens observerade lågvatten är marginal; inga data ligger där.

Kapning tar bort hela suffixet innan någon nästa input-/rasterkonsument kan köras. Detta betyder en transaktion för konsumenterna, inte en enda atomär 6502-skrivning och inte konstant exekveringstid. Growth-replay körs först; ett snitt återställer bara den träffade rankans timer till 150. Den andra rankans timer fortskrider i samma uppdatering. All cache räknas om efter förändringarna.
