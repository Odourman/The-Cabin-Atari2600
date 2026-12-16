# THE CABIN – ROM DEVELOPMENT → MAIN
## HELD AXE IV / RESERVE-FREE BANK0 RECOVERY – ISOLERAD KVALIFICERING
2026-12-16

**THREE_ISOLATED_ARMS_SCOPED_PASS / EXACT_CYCLE_RECOVERY_MEASURED / RESERVE_297_PASS / OBSERVER_QUALIFIED / OLD_DIAGNOSTIC_VB_FAIL_RETAINED / INTEGRATION_AUTHORIZATION_REQUIRED / NO_PROMOTION / STOPP_TO_MAIN.**

Mandat: MAIN #47 [7779831220](https://github.com/Odourman/The-Cabin-Atari2600/issues/47#issuecomment-7779831220), HEALTH [15feee63](https://github.com/Odourman/The-Cabin-Atari2600/blob/15feee63a94ce59eda40e630f5f215d3dc1bd221/analysis/held_axe_iii_resource_feasibility_i/REPORT_TO_MAIN.md) och separat uttryckligt användarmandat för H/M/W. Ingen integration, ingen annan optimering, ingen ändring av timer, guards, bankgates, kernelflöde eller spelmekanik. III och VII förblir frysta. Arbetsmiljöns bifogade Project Sources 00–07 kunde inte materialiseras; direkt auktoritativ MAIN-order och exakt Drive-original användes. Inga påståenden om läsning av otillgängliga bilagor.

## 1. Exakt bas och isolerade ROM
III CORE SHA-256 `3a10b62b5658648ed21cc739e9ba5e3be34794b8f53a8141d4a30a636ec1390b`, 590/590 manifest PASS. Ren återgenerering och assembler av III byteidentisk med original: NTSC F6 16384 byte `84b6304200f62d9d7057c81ad1ca9a014354eade96667b0e349519333a689853`. Varje arm bygger självständigt från samma III-källträd, inte från annan arm.

| Arm | SHA-256 | Ändrade binärbyte per bank | Netto nyttolast |
|---|---|---|---:|
| HUD H | 4a9d31ee628df2a326aa8aff7bc6bb1a0bd96df63f1f72ca92b61c6c8713fd09 | 220/0/0/0 | +90 |
| MonsterPtr M | f67908173cc8e6c11e752bf4e645cb7f6324cdd033eba70cdff265d88de9378f | 79/0/0/0 | -8 |
| PrepWall W | 3b3d00ac8e9d266d93ef23d2fb233079ac9c6ac4da4f7ed64f8fa62e84b48ef1 | 48/0/0/0 | +1 |

Alla 16384 byte/NTSC F6; bank1/2/3 byteidentiska mot III. Bank3 FD7C–FEA4: exakt 297 EA, noll reservallokering. H tillåtet diff F0D1–F0F7 + F970–F9D3 + FC96–FCF9; M F092–F0F7; W F0C3–F0F7 + F9D4–F9D7. Faktiska diff-offsetar i build4.json, samtliga gemensamma symboler oförflyttade; Position F0F8, PrepRows F10B, FullRows FA00, Mask1 FC00, Mask2 FD00 och gate/vektorer pinnade. Inga nya RAM- eller stackplatser, inga nya JSR eller bankgates. 117 byte RAM + 11 stackbudget oförändrat, Mix36/Prep27 bevarade. Samplad stack6 max. 2→12/10/5 byte NOP-pad för H/M/W. H ändrar render.inc + clock_bcd.inc; M och W endast render.inc. Tabeller före genererade render_data.inc align, så ny regenerering inte raderar ändringen.

## 2. Instruktionsmodell, liveness och layout
H: gamla F0D1–F0F2 34→24 instruktionsbyte, JMP F0E9, pad F0EC–F0F7. ClockOnes F970–F9D3, ClockTens FC96–FCF9 (ersätter ClockBCD, inga andra konsumenter i .inc/asm/py). Writeordning A8,A7,AA,A9 bevarad. Min 0..99/sek 0..59, ClockTick mättad 99:59, InitGame clear. 6000 giltiga MM:SS-fall på faktisk maskinkod, -20 i alla. X och A samma, V oförändrad; Y/C får skilja innan DiagonalSeamPrepare LDY #39/LDA RenderInk/CMP #$0C. V skrivs över av BIT före eventuell senare V-branch (se nedan). Inga nya page crossings: F970+99=F9D3, FC96+99=FCF9. F96E/F96F och alignment oförändrade.

M: gamla F092–F0B0 31→23 byte, JMP F0EB, pad F0EE–F0F7. LDA SpriteLo,X; SEC; SBC ObjectY; STA MonsterPtr; LDA SpriteHi,X; SBC #0; LDY ObjectY; STA MonsterPtr+1; CPY #248; BCC ObjectYPositive; INC MonsterPtr+1. Positiv och negativ väg -12. 3328 maskinkodsprov (13 spriteindex × samtliga 256 råa Y-värden), exakt E0/E1 och C/V/X; all annan RAM lika förutom medvetet borttagna A4/A5-skrivningar. LDA ObjectMask och LDY #99 definierar A/N/Z/Y innan de konsumeras. LDY läser E1 innan STA MonsterPtr+1. E0 ObjectX förbrukad vid PrepareWideObject/Position; E1 ObjectY förbrukad vid LDY. ObjectType>=13 fallback index11 kvar; Y för Girl 0..88, monster rörelsegräns i MON_MAX_Y och axans negativa/positiva klippkontrakt. Modell av spritepekare för index0..12, Y0..99/F8..FF, rad0..99: 1457 unika effektiva, 474 unika wrong-page adresser, inga konflikter med F970–F9D7. Tidigare HEALTH konservativa adressmodell återbrukas; inte universell godtycklig RAM-injektion.

M scratchliveness: alla 691 observerade ObjectValid-entries följdes till båda Mix0-skrivningarna ($A4/$A5, bank0 F165); 0 läsningar av gammalt värde före overwrite, 0 alternativa writes eller öppna faser. Synlig snapshot tidigare i fasen har väntad skillnad A4 i 691, A5 i 683 frames; samtliga 117 post-frame RAM matchar. Ingen annan visible RAM-diff. Källspår: AfterLogic → DiagonalSeamPrepare → RC1PreHud → WaitBlank → ToTop; PrepFlag nollställs utan alternativ gren, TopHud läser A7–AA (inte A4/A5), jmp ToPrep, PrepRows skriver Mix0 för index0..8 före ToTop/TopWood/ToFloor. Resultat-/resetvägar i bank3 ändrar inte denna sekvens när ObjectValid exekveras; när den inte exekveras är ROM identisk. Ingen NMI/IRQ-path i spelets reset SEI-flöde. $26 VDELP1 tidigare exakt 12 cykler i samtliga 691 observerade entries; värde/ordning och pixelresultat identiska. Inte blanket bevis för okategoriserade RAM-tillstånd eller fysisk hårdvara.

W: gamla F0C3–F0D0 14→11 instruktionsbyte; JMP F0F0, pad F0F3–F0F7. WallPrepTable F9D4–F9D7 = 02/12/22/32, x0..3, inga page crossings. DoorOpen boolesk: ClearRAM/InitLoop 0, EnterMonster/Spawn 1 (game.inc 516), DoorTouch 0 (568), inga andra explicit writers; registerindex X ersätts direkt av LDX MinBin, C av HUD LSR eller DiagonalSeamPrepare CMP, V konsumeras inte av renderer; BIT $80 skriver V i synlig kernel och senare spelvägars BVC/BVS föregås av mode-BIT. 48 kodmodellfall (alla fyra doors × C/V × tre X-startvärden), -6 i alla; samma PrepWall och A/Y/SP, inga nya RAM. F96E/F96F noll och FA00 fast. Ingen PrepRows/kerneländring.

## 3. Native miljö och observer
Gemensam godkänd V1 från Drive (aktuell mapp återläst), zip SHA `b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b`; inner tar SHA och samtliga kitmanifestposter PASS. DASM 2.20.14.1 (Debian 2.20.15~20201109+really2.20.14.1-2), Stella 6.7.1, Gopher2600 v0.55.0. Faktisk ny SMOKE_PASS, exit0 (dasm två byteidentiska 4K-testbyggen, Gopher 1800-frame add/run 1 success/0 fail, Stella fire press/release palette PASS). Xvfb ej installerad; återanvänd kvalificerbar host-only Xorg dummy adapter med låst displaystart, godkänd oförändrad X11-helper SHA `9f9ea24ba4455e2def84802a656775fabded7c90c19975fad296593804427c37`, ImageMagick /usr/bin/magick-im7.q16; ingen ändring i kit. Xorg är inte Xvfb. Källträd/kitmanifest och smoke-logg arkiverade.

Observer exakt arkiverad SHA `2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c`; separat native-kvalificering III Normal control 130 full/no-bus: exakt all 117 RAM/visible RAM, RGB, P1, input, 67 653 PCM samples, audio registerfas, poll/resume. 14/14 III base replays matchar arkiverade CORE rows/meta/fixture readback i valda prefix. Detta är reproduktion och kvalificerad utvecklarobserver, inte oberoende VERIFICATION.

## 4. Native resultat
53 körningar, 2946 frames (14 bas834 inkl 130 no-bus, 13×704 per arm), 2787 mogna frames. Fem negativa familjer plus två repeats: exakt original fixtures/tapes, 24-frame prefix (target f11/f12). Övriga valda normal/expert control 130, plant_both 106 och dual_both_hit32 per mode. Ingen ny bred kampanj; tidigare III/II giltig mekanikevidens bevarad. 44/44 fixture readbacks; full laddad ROM-hash och faktisk input match. Alla 39 armpar mot III: samtliga 117 post-frame RAM, RGB/Raster/P1-mask, input, ljudregistervärden/ordning/fas och frame-aligned PCM identiska; M endast väntad scratch vid visible sample enligt ovan. 37 298 088 kontrollerade ROM-bussläsningar, 37 452 hotspots (bas+armar), 0 mismatch eller reservwritefel. Armarnas per-frame TIA register/writeorder-värde (WSYNC-strobedata normaliserad, FNV64 sekvensdigest) matchar i samtliga 704 frames/arm. H: 2764 verifierade tabelläsningar, W 691; noll fel index/adress/värde eller oavsiktlig tabelläsning. 691 F96E RTS-dummy per arm, 00 oförändrat. M: 691/691 overwrite före läsning, ingen stale-read. SAFE_HOLE/SAFE_FORBIDDEN_READ förekommer i matchat antal och är tidigare scope-reservationer, inte ovillkorlig guard PASS.

| Arm | Ny CPU/VB i alla 665 mogna frames | Max VB | Max OS | Frame-aligned PCM mot III |
|---|---:|---:|---:|---:|
| III | 0 | 2629 | 1104 | referens |
| H | -20 | 2609 | 1104 | 0/362825 avvikande |
| M | -12 | 2617 | 1104 | 0/362825 |
| W | -6 | 2623 | 1104 | 0/362825 |

Mått timer-start till första poll, ej faktisk VBLANK-off. Alla 2787 mogna frames raster262 och synlig192 (14592 CPU per synlig intervall), två polls bit7 av vid första, max stack6, OS<=2150. Samtliga sista och tidigare WSYNC-resume cykler, OS-poll, antal synliga linjer identiska för varje mogen frame i armparen. Naturliga control maxima III1710, H1690, M1698, W1704. 1642 ljudregister-events/arm exakt fas; PCM 0/1 088 475 samples över tre armar. III mot II tidigare PCM-phase FAIL kvar i sin tidigare jämförelse; ingen ny dispens eller hörbarhetsgaranti.

| Negativ familj / frame | III | H | M | W |
|---|---:|---:|---:|---:|
| Expert direct f11 + repeat |2621|2601|2609|2615|
| Expert antecedent f12 + repeat |2621|2601|2609|2615|
| Normal direct f11 |2621|2601|2609|2615|
| Expert predecessor f12 |2629|2609|2617|2623|
| Normal predecessor f12 |2629|2609|2617|2623|

Exakt -20/-12/-6 CPU efter sista positionerings-WSYNC, även i alla 7 negativa ramar. Inga nya negativa frames, inga observerade pixel-/spel-/audio-/timingregressioner. Isolerad VB2600 FAIL kvar i samtliga tre (max +9/+17/+23); detta är förväntat och inte dispens. Integrerad modell 2583/2591 (marginal17/9) fortfarande modell; inte assemblerad eller uppmätt. Ingen automatisk additivitet.

## 5. Beslutsförslag
Rekommendera att MAIN överväger alla tre isolerade armar för separat uttrycklig integrationsauktorisation, med särskild adjudicering av M:s avsiktliga scratchliveness och $26-fas. Bevara exakt III-ROM-bas och tidigare negativa evidens; ingen human-speltest, merge, product promotion eller integration här. Vid godkänd separat integration: två rena byteidentiska slutbyggen, samma fem familjer plus relevanta normal/held/respawn/regrowth/reset/select; full RAM, pixels/audio/PCM, VB2600/OS2150 och raster262/192, oberoende VERIFICATION. Ingen fysisk Atari eller universell WCET bevisad. All gameplay/balans-/grafik-/ljudmekanik kvar i oförändrad kod; vissa längre mekanikscenarier återbrukar III/II-evidens och är inte nativt omtestade i IV. Ingen bank2-optimering, timerökning, reserv, Q/D/L/R2/R3/R4/PAL/H6.

Reproduktion: work/REPRODUCE_IV.md, implement4.py, model4.py, native4.py, rescan4.py, scan3/4.cpp, audit4.py, verify4.py, build4.json, qualification4.json, observer_checks4.json, exakta ROM, källträd, listningar, fixture/tapes, full råbuss/native frame/audio/input-filer och respektive manifest. Drive leveransmapp: https://drive.google.com/drive/folders/1iQiCSUmCLlBRmyblX2RY7rL3Vb9IeUMW. Fullständigt arkivindex separat. STOPP → MAIN.
