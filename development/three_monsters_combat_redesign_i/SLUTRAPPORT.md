# THE CABIN – Three Monsters & Combat Control Redesign I

**BUILD_PASS / DEVELOPER_EMULATOR_PASS / PLAYTEST_CANDIDATE.** Utvecklarkandidat, inte release. Oberoende VERIFICATION och fysisk Atari/RetroN 77 är inte utförda.

- NTSC, standard F6, exakt 16 384 byte. ROM SHA-256 `75c6deab43de25f1e155afc796bb214de868ffdab41b1850b771ad33cdabbf83`.
- Källcommit `901535efa52a21acaa642c5a71279883cc7e6814`, `romdev/three-monsters-combat-redesign-i`. Basen är fryst Difficulty Rebalance II, commit `48bb84ed041bf546756277fb4a72bd7c4ca660bd`, ROM `313ab3d2e2cfd7c2466c9fa4a91f3b36c215e638de82dbd0ee24c4c0a41d5e70`. Ingen historisk gren, ROM eller kandidat ersatt.
- [Ägarauktoriserad arbetsorder](https://github.com/Odourman/The-Cabin-Atari2600/issues/47#issuecomment-7874593378). Ingen merge, cutover, promotion eller release.

## Spelbeslut

1. De två ordinarie dörrarnas laddningar och kurvor är kvar. Tredje platsen blir möjlig så snart båda dörrar är öppna och de två ordinarie monstren lever, även i minut 0 och i båda lägen. Första behöriga ankomsten använder den befintliga tvåticksgränsen för öppna dörrar; det är ingen upplåsning efter viss speltid. En efterföljande död laddar samma minut-/dörrklass/RNG-kurva som ordinarie monster och räknar ner då villkoret åter är uppfyllt. En stängd dörr tar inte bort ett monster. Det tredje använder samma HP-, fart-, styr-, broms-, kollisions- och knockbacklogik.
2. FIRE begär slag direkt när det är tillåtet. Hållen knapp upprepar var åttonde bildruta, sex aktiva bildrutor per slag. Samma slag kan träffa varje mål högst en gång; riktningen låses för det aktuella slaget och nästa kan riktas med joysticken. När FIRE släpps med riktningen kvar står spelaren still. En faktisk neutral joystickprovtagning återaktiverar rörelse. Hållen FIRE från titel/RESET startar inte ett oavsiktligt slag.
3. En TIA-kanal för objekt delar presentationen mellan de tre riktiga aktörerna och yxan. Den cykliska väljaren omfattar alla berättigade objekt under stabil uppsättning. När tre och yxa konkurrerar kan en sprite saknas i upp till tre cykliska bildrutor; en helt urklippt yxa ersätts med levande monster om ett finns. Det synliga objektet avgör inte träffbarhet eller kroppskontakt.

## Bygge och utvecklarkvalificering

| Kontroll | Faktiskt resultat |
| --- | --- |
| Gemensam godkänd toolchain | Färsk **SMOKE_PASS**, DASM/V1, gemensamt X11-script med arkiverad scoped Xorg-adapter |
| Byggen | Två rena byteidentiska byggen. Separat ombyggnad från återläst publicerad källa gav samma ROM. |
| Stella | 93 processer, 10 571 mogna bildrutor: 262 totala/192 synliga linjer. Högsta uppmätta VBLANK 2 287/2 600 cykler, overscan 1 955/2 150, stack 7/11 byte. Fyra PA7-bit6-händelser i controllerprov var joystickkanter, inte timerunderflöde (bit7); båda gränser höll. |
| Gopher2600 | 1 500 Classic- och 2 300 Expertbildrutor, 3 796 efter kallstart med 262 linjer; tre monster observerade i båda lägen, från fristående kontrollsekvenser återskapade utifrån de fysiska knappkommandona. F6-hotspots och stack, högst 7 byte. |
| Observer | Separat på/av-par på identisk ROM, tape och fixture: lika bild, P1-mask, RAM, raster, tidsstämplade ljudregister och 23 637 förseglade PCM-prov. Osynkad ljudsvans efter sista bildcallback utelämnad. Bussspår: 609 407 vanliga ROM-läsningar, 467 F6-växlingar, 0 auditfel. |
| Naturligt spel | Exakt fysisk Stella-input återspelad på slutlig ROM, utan testinjektion. Första tre-monsterförekomsten i Classic vid bildruta 433 (minut 0, sekund 6), Expert vid 678 (minut 0, sekund 4). Båda original levde och båda dörrarna var öppna. 156 respektive 30 levande bildrutor med tre monster; se TIA-videorna. Det stänger den konkreta tvåmonsterspärren, inte ett bevis mot alla tänkbara strategier. |
| Styrning/meny | 16 riktade fysiska controllerassertioner (åtta per läge), samt 11 meny-/RESET-/DIP-/rekordprov. |
| Diagnostik | 34 riktade eller ommappade historiska scenarier, 48 samtidighets-/timingextremer, fyra särskilda offscreen-prov. Inkluderar nekad spawn, dörrstängning med levande tredje, knockback, samma yxslag utan dubbelträff, tredje träffas när en annan spriteslot visas, dold kroppskontakt, plantor och snabba riktningar. Kontrollerad injektion är diagnostik, inte naturligt spel. Syntetiska 235-fartsvarianter är adversariala, inte nåbarhetsbevis. |
| Modell | 23 040 HP/fart/entré/RNG-jämförelser, 18 432 respawnjämförelser, 19 008 pixelkontaktjämförelser på kompilerad 6502-kod; 64 kombinatoriska urvalsfall separat. Tredje slotten läser samma befintliga styr- och väntetabeller. |
| Resurser | 128 byte fysiskt RIOT-RAM, ingen extra hårdvara. De 297 skyddade ROM-bytena i bank 3 FD7C–FEA4 är byteidentiska. De gamla artefakterna och huvudgrenen är orörda. |

## Teknik och avgränsningar

HP, X/Y, fart, ackumulator, stun och chase är treplatstabeller. DoorOpen förblir två fysiska dörrar. Den extra timern lagrar dörrsida endast när tredje aktören lever; den blir en nedräkning vid död. Fasöverlapp: Walk delar BEs renderingsscratch först efter läsning för pose, Swing delar B9 med Draw/Mix först efter att objektritningen valts. Tidigare skriv-only diagnostikbyten frigjordes för aktiva tillstånd; inga reserver lånades. Kroppens pixelorakel och yxans träffmask täcker alla tre före ritning. Bit 2 i hitmasken tillhör tredje platsen.

Rörelser och dörrarbete ligger i overscan. En återstående RIOT-timer på mindre än 18 tick vid redo FIRE flyttar behandling av slaget till VBLANK. Kroppskontakt och eventuell rankträff slutförs före synlig ritning. En redan dödlig genomgång tar bort möjligheten till nytt slag. Tunga äldre och nya extremfall drev ändringen; de tidigare misslyckade layout- och deadlineproberna är inte leverans-ROM. Fasfördelningen flyttar vissa ljudregistreringar inom bildrutan; påståendet är inte absolut PCM-identitet mot basen. De publicerade filmerna är autentisk emulerad video och TIA-PCM från slutkandidatens egna förseglade frame-/samplespår, med visningsskala och MP4-kodning, inte komponerad musik.

Siffrorna anger uppmätta, avgränsade tester; ingen universell WCET eller originalhårdvarukompatibilitet påstås. Oberoende kvalificering ska vara en separat uppgift.
