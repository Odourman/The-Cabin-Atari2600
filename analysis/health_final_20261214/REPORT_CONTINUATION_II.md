# THE CABIN – HEALTH FINAL, fortsatt forensisk granskning II

2026-12-15 | PARTIAL / AUDIT INCOMPLETE / FROZEN VII / NO PROMOTION.

## Nya fynd

### De 470 tidigare oklassificerade ROM-bytena

Samtliga har nu en härledd plats i assemblerlistningen och ett identifierat fysiskt ursprung:

- 264 nollbyte är utlagda vid åtta `align 256`-övergångar, i bank 0, 2 och 3.
- 204 byte `$FF` är utfyllnad mellan bankslut och fasta gateways eller mellan separata `org`-adresser i bank 0–3.
- Två byte i bank 1 `$F169–$F16A`, `90 F9`, är en faktisk `BCC AltEligible`. Den tidigare inventeringens filter hoppade felaktigt över raden på grund av ett likhetstecken i kommentaren. Detta är ett fel i inventeringsverktyget, inte i ROM:en.

`470_GAP_ANALYSIS.csv` redovisar varje adress, byte och ursprung. `ROM_MAP_REVISED.csv` har 16 384 byteposter utan dubbelräkning. Detta är en ursprungsklassificering, inte ett bevis att fyllnad är oanvänd. Oavsiktlig exekvering, spriteguards, indexerade läsningar, dummyaccesser och tid beroende av sidplacering är inte uttömmande utredda. Inget område rekommenderas för allokering eller borttagning. Byteinnehåll och adresser kontrollerades mot fryst ROM och arkiverade DASM-listningar. Av de redan tidigare klassificerade områdena har inte samtliga fått en fullständig ny funktionsgranskning.

### Kontroll av tidigare rörelsemodell

`motion_vii.py` använder rankkatalogen och Python-slicing utan att själv underkänna för lång ranklängd. Det används av själva rörelsesammanställningen samt av `branch_vii.py` och `trap_retry.py` via `probe`. `invariants_vii.py` använder ett separat uppslagsregister baserat på faktiska ROM-tabeller och klassificerar felaktig rankbas/längd.

För att undersöka om just den kända trunceringsrisken påverkade tidigare resultat kontrollerades råa RAM-observationer oberoende med katalogens längder, korrekt ägarhalva och 16-bytejusterad bas:

- STRESS II: alla 101 banor och exakt 911 867 levande frameposter i `invariants_final.log` återfanns i råarkiven med identiskt antal per bana. Noll fall med fel bas/ägare eller för lång ranka i dessa levande snapshots. Det är poster inklusive tidigare replayer, inte oberoende individer eller fullständig in-frame-spårning.
- Den senare verifieringens sex banor i `motion_new.json` samt det äldre originalspåret till fällan: 177 370 levande snapshots kontrollerade, inga ogiltiga värden av nämnda slag. Överlapp förekommer mellan materialet och siffrorna får inte adderas som oberoende data.
- De sex ytterligare diagnostiska spår som fanns i de skannade STRESS II-arkiven hade inga levande snapshots med fel bas/ägare/längd. Detta täcker inte samtliga projektets diagnostiska fixturer.

Den första delvis initierade frame 1 i dessa spår flaggas av kontrollen eftersom den andra ägaren ännu har bas 0; den är inte en levande gameplay-snapshot och har redovisats separat. Byte av vägar inom en bildruta, alla referensmodellens andra antaganden och tidigare tester vars råspår inte ingick har inte verifierats av denna kontroll. Tidigare scoped resultat behöver därför inte underkännas på grund av den här specifika observerade begränsningen inom de skannade posterna, men generell verktygskvalificering är inte utförd.

### Statiska kontrollflödesprover

Från arkiverade listningsinstruktioner avkodades 427 relativa branchmål; samtliga träffar igenkända instruktionsstarter i samma bank, 44 passerar en sidgräns. Dessutom avkodades 78 direkta JSR och 189 direkta JMP; varje adress sammanfaller med en listad instruktionsstart i samma bank. Detta är syntaktisk destinationskontroll, inte en komplett bankmedveten kontrollflödesgraf. Bankväxling efter hotspotaccess, data som exekveras, flaggliveness, fall-through, RTS och nåbarhet kvarstår. Resultaten och källadresser finns i `BRANCH_TARGETS.csv` och `ABSOLUTE_TRANSFERS.csv`.

## Status och återstående arbete

Miljöåterställning och faktiska SMOKE_PASS återanvänds från föregående kontrollpunkt; ingen upprepad lokal X11-felsökning eller ny native-kampanj har utförts i denna fas. ROM SHA-256 före och efter fasen är `9d7f3ebf9e6189a15430502c1bee07e1c202360a818edf1562fc47d281d3049d`. De kända värdena VB2629/2600 FAIL, universell WCET UNPROVEN och fysisk hårdvara NOT TESTED är oförändrade.

Den ursprungliga fullständiga arbetsordern är ännu inte slutförd. Kvar står bland annat faktisk bank-/bussanalys inklusive dummyaccesser, fullständig RAM-/registerliveness och stackövre gräns, all kontroll av tabell- och pekarintervall, bevisad död kod/data, riktad nativeanalys av uppstart/omstart/modebyte, kompletta referensmodeller för spelmekanik samt temporal grafik och ljud i extremtillstånd. Ingen allmän PASS eller slutlig KEEP AS IS-kvalifikation utfärdas. Två ROM-källkommentarer och den identifierade modellbegränsningen kvarstår som underhållsfynd; ingen produktionskod har ändrats. Kontrollerna visar inte något nytt konkret naturligt spelfel, men utesluter inte att ett sådant finns.

Råreferenser: tidigare [verifieringsmapp](https://drive.google.com/drive/folders/1rWo09Q9SFg2mJ0ZNg9ahsbcl4dNiBJdF), [stressmapp](https://drive.google.com/drive/folders/18-wDVnnTt_ScnQNrMi0y3XsL8hT8ck_k) och aktuell [HEALTH-mapp](https://drive.google.com/drive/folders/1rrCmcqcWVShfl1-TirZH80_Gfg3ruo_K). Reproduceringsskript och hashar bifogas separat.

Ytterligare bankkontroll på fryst binär: samtliga 17 gemensamma gateway-ingångar har kontrollerats från alla fyra ingångsbanker, totalt 68 fall. Hotspotoperanden pekar på avsedd bank och nästa instruktion i den banken är avsett JMP-mål eller RTS. Även det separata bank1→2→1-flödet för durability och bank3→2-flödet för knockback matchar sina statiska bytes och symboler. Kontrollen förutsätter F6-beteendet vid LDA och bevisar inte faktisk busstrafik, inga oavsiktliga hotspots eller korrekt stack/liveness.
