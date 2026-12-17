# THE CABIN – VERIFICATION → MAIN
## HELD AXE IV INTEGRATED – INDEPENDENT FINAL DELTA QUALIFICATION
2026-12-17

**INDEPENDENT_BUILD_PASS / KNOWN_SEVEN_DIAGNOSTIC_WITNESSES_PASS / INTEGRATED_38_CYCLE_RECOVERY_CONFIRMED / FUNCTIONAL_GRAPHICS_AUDIO_DELTA_SCOPED_PASS / RESERVE_297_PASS / HISTORICAL_AUDIO_AND_GUARD_LIMITATIONS_RETAINED / TECHNICAL_HOLD_PENDING_MAIN / NO_PROMOTION / STOPP_TO_MAIN.**

### Mandat och identitet
Project Sources 00–07 (rev 2026-12-14) lästa. Senare användarmandat styr detta avgränsade verifieringsscope, inte tidigare VII-frysning eller release. Bindande spec [7789067841](https://github.com/Odourman/The-Cabin-Atari2600/issues/47#issuecomment-7789067841), utvecklarrapport [7789649102](https://github.com/Odourman/The-Cabin-Atari2600/issues/47#issuecomment-7789649102), leveranscommit 3b3fe693e1a724de0d818c4c79d48e1ee7f6f0fb. Compare mot 47f7114d7c8e25b2c1ba0d930ab2e4906a36a826: 6 tillagda leveransfiler, 6 commits, inga ändrade produktionsfiler. Alla 6 GitHub-blobs kontrollerade mot lokala original med Git blob-SHA. CORE från tidigare faktisk Drive-readback kopierad till separat arbetskatalog; ny Drive-metadata och faktisk lokal SHA/byteantal matchar. CORE SHA256 cfcc475d106caf3a84083486f887d143e2402a287180db5a011e7ee96b77d9be (24 284 995 byte), ZIP CRC PASS; 488/488 manifestposter, 489 unika filmedlemmar inklusive manifestet, inga olistade nyttolastfiler. Ingen full ny hämtning av RAW01–12. Två lokalt tillgängliga RAW03/06 matchade deras leveransindex SHA och används för UI-tapes med verifierade individuella manifestposter.

III bas SHA256 84b6304200f62d9d7057c81ad1ca9a014354eade96667b0e349519333a689853.
IV fryst SHA256 **26e76960dbc6f2603b13c25655bf4cec7f79856692248dce5428a94e3d3169a9**, NTSC F6 16384 byte. Ett rent III-bygge, två rena IV-byggen i nya kataloger inklusive generator; båda IV byteidentiska med oberoende källa i CORE och Drive-readback-ROM. Toolchain V1 zip b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b och oförändrad X11-helper 9f9ea24ba4455e2def84802a656775fabded7c90c19975fad296593804427c37 verifierade mot aktuell Drive-metadata; kit SHA-manifest 50/50. DASM 2.20.14.1 (Debian paket 2.20.15~20201109+really2.20.14.1-2), Stella 6.7.1, Gopher2600 v0.55.0. Ny faktisk SMOKE_PASS, exit 0; två Gopher-regressioner med 1800 frames; ny Stella press/release palette. Samma host-only Xorg dummy adapter som utvecklaren, inte Xvfb; godkänd kit/helper oförändrade.

### Oberoende statisk verifiering
272 ändrade bytes, bankdiff 272/0/0/0. Varje offset ligger inom bank0 F092–F0F7, F970–F9D7, FC96–FCF9. Endast render.inc/clock_bcd.inc skiljer källor. 1248 gemensamma bankvisa symboler oförändrade, 23 EA före Position, 204 nya/ersatta tabellvärden korrekta. F96E/F96F byteidentiska; fasta entries Position F0F8, PrepRows F10B, FullRows FA00 och Mask1/2 FC00/FD00 bevarade. Bank3 FD7C–FEA4 = exakt 297 EA. Ingen ny timer, RAM/stack, bankgate, guard eller spelkod. H: två oberoende siffertabeller sparar 10 cykler per klockvärde (20 totalt), M: fyra redundant zp loads/stores bort (12), W: 12 cyklers shift/add → TAX + absolut indexerad tabell (6). Inga tabell-page-crosses vid giltiga index. Actual-ROM-modellen 24 000 fall är återanvänd utvecklarevidens, inte räknad som ny native-verifiering.

### Ny native-verifiering
Exakt observer SHA256 2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c. 37/37 körningars rows/meta/fixtures matchar arkiverade motsvarande rader; Normal III full/no-bus 130 frames, 67 653 PCM identiska; separat observerkontroll i detta scope, inte generell emulator-/instrumentkvalificering. Egna nya 37 körningar: 4 886 frames, 4 775 mogna; IV 18 körningar/2 378 frames, 2 324 mogna. 18 III→IV par plus ett III full/no-bus par. Återanvänd samma indata/fixtures, egen separat exekvering och nya råutdata, oberoende check_static/check_delta utöver återanvänd scan3/scan4/audit4. Inga produktändringar.

VBLANK timerstart→första poll: −38 i 2303/2324 mogna IV-frames, 0 i 21 result/select utan renderprefix. Samtliga sju negativa vittnen (fem familjer inkl två repeats) reproducerade i III och IV utan dispens:

| Familj | Frame | III | IV | Delta | OS | Marginal VB |
|---|---:|---:|---:|---:|---:|---:|
| Expert manual_zero | 11 | 2621 | 2583 | -38 | 1104 | 17 |
| Expert manual_zero repeat | 11 | 2621 | 2583 | -38 | 1104 | 17 |
| Expert fresh_positive_antecedent | 12 | 2621 | 2583 | -38 | 1104 | 17 |
| Expert fresh_positive_antecedent repeat | 12 | 2621 | 2583 | -38 | 1104 | 17 |
| Normal manual_zero | 11 | 2621 | 2583 | -38 | 1104 | 17 |
| Expert predecessor | 12 | 2629 | 2591 | -38 | 1092 | 9 |
| Normal predecessor | 12 | 2629 | 2591 | -38 | 1092 | 9 |

F11 timerstart 181373, första poll 183994→183956, sista före poll WSYNC 183706→183718 i båda; f12 timerstart 201285, poll 203906→203868 (antecedent) eller 203914→203876 (predecessor). Sista före poll WSYNC 203618→203630 respektive 203613→203630, exakt samma i båda ROM. Samtliga mogna WSYNC-resume och OS lika; två polls med bit7 klar, raster 262/192, synligt 14592 CPU. Max VB2591/2600 (9 marginal), OS1382/2150 (768), natural utan fixture 1672/1382, samplad stack6/11 (5). Inga nya budgetfel i detta scope. Diagnostiska vittnen fortsatt diagnostiska, ej påstådd naturlig nåbarhet eller universell WCET.

### Delta, liveness, grafik och ljud
278 226 jämförda post-RAM byte (117/frame) identiska; alla inputlässekvenser, 13 fixture readbacks per arm, RGB och P1-mask lika. Normal/Expert kontroll, expert held-start och dual monster, normal plant-both, expert regrowth, respawn slot0 Normal och slot1 Expert, sen dual contact Normal; tidigare giltiga spegelprov och långtids-/mekanikevidens återanvänds. Båda 650-frame UI-replays av arkiverade verkliga konsol-inputs (inte nya keyboardcaptures) identiska: Normal rekord 00:06 f485→live495, Expert 00:05 f443→live454; RESET, SELECT, record, FIRE. Matchade frames verifierar bevarat delta mot III, inte allmän ny verifiering av hela spelet.

Visible scratch endast A4/A5 (2339/2293 frames), inte persistent speltillstånd. Full-bus 797 TIA writeorder-digests lika (WSYNC-strobedata normaliserad); 782 M overwrite före stale read; $26 VDELP1 tidigare exakt 12 cykler på 782 prefix, utan ny pixelavvikelse. 3910 korrekta H/W table reads, 782 F96E dummy, noll stale/idxbad/unexpected. Kandidat 10 550 794 ROM reads / 10 379 hotspots, inga observerade bank/ROM/reservwritefel, samplad stack max6. 2027 SAFE_HOLE och 2027 SAFE_FORBIDDEN_READ vardera i kandidatens scope; exakt matchade äldre normaliserade signaturer mot III, ingen ny guardavvikelse. Dessa är **inte global guard PASS** och omklassificeras inte. 

III→IV audio: 5199 registerevents med identiskt värde/ordning/absolut fas, 0/1 237 666 avvikande frame-alignade PCM-samplingar, samma sample count per frame och identiskt gemensamt råprefix (hosttail exkluderad). **Äldre II→III PCM FAIL 14 746/1 297 402** kvarstår separat (7778330664); äldre I→II 86 245/3 379 686 råprefix annan metod/scope. MAIN 7776120588 kräver praktiskt likaljud vid eventuell tolerans; hörbarhetsbedömning saknas, ingen ljuddispens ges av IV-resultatet. Ingen fysisk Atari-hårdvara testad.

### Evidens och disposition
Ny verifiering fokuserar på exakta vittnen och relevanta regressionspar. Fullständiga skannade rader, nya native RGB/P1/PCM, receipts, run metadata, SHA på alla tracefiler och reproduktionsscript sparas, tillsammans med råa bussloggar för alla sju vittnespar, observerkontroll/representativ Normal control och UI. Övriga råa bussloggar från nya körningen ej duplicerade i publicerat paket; exakta avledda resultat och reproduktion bevaras, utvecklarens fulla RAW-paket finns separat. Rapporten ger scoped PASS för integrerad delta/tid i kända vittnen, inte ovillkorlig teknisk kvalificering. Tidigare PCM/guardbegränsning, universell WCET och fysisk hårdvarukompatibilitet kvar. MAIN adjudicerar, ingen automatisk mänsklig testgrind, merge, optimering, reservallokering eller produktpromotion. Ingen implementation utförd.

**STOPP → MAIN.**
