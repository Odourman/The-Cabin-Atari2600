# THE CABIN – MAIN II | Beslut 18: minimera flimmer utan nolltolerans

**Datum:** 2026-11-05  
**Beslutsägare:** Användaren via MAIN II  
**Status:** GÄLLANDE DESIGNFÖRTYDLIGANDE  
**Relation:** Preciserar och har företräde framför eventuell tolkning av `17_MAIN_II_BESLUT_OKAD_FLIMMERTOLERANS_2026-11-05.md` som att kraftigt flimmer vore önskat eller inte värt att reducera. Beslut 17:s krav på begriplighet och åtskild spel-/renderlogik består.

## Användarens uttryckliga förtydligande

> Målet ska inte vara "inget flimmer" men det är ju bra om det flimrar så lite som möjligt så klart.

## MAIN II:s bindande tolkning

1. **Optimeringsmål:** Minimera synligt spriteflimmer så långt det är praktiskt möjligt inom Atari 2600:s hårdvara och spelets beslutade utformning.
2. **Ingen nolltolerans:** Synligt flimmer är tillåtet och är inte i sig FAIL. Om acceptabel spelbarhet kräver flimmer framför att ta bort ett monster, dölja en farlig rankspets eller ändra reglerna, kan flimmer vara det bättre valet.
3. **Jämför likvärdiga lösningar:** Vid likvärdig spelbarhet, korrekt grafik, resursbudget och stabilitet ska lösningen med mindre störande flimmer föredras. Prioritera inte flimmerreduktion om den förstör andra viktigare krav eller gör kerneln orimligt komplicerad.
4. **Spelarens synlighet:** Flickan ska vara lätt att följa. Tidigare uttryckligt förbud mot att flickan försvinner *på grund av yxan* kvarstår.
5. **Farliga spetsar:** De två ljusgröna rankspetsarna ska förbli tydligt identifierbara som faror. Flimmer får inte orsaka missvisande eller oläsbara hotindikatorer.
6. **Monster:** Monster får flimmermultiplexeras när TIA-resurserna kräver det. Sträva efter mindre störande flimmer om det kan åstadkommas utan att offra regler, pixelmål, registrens tidsgränser eller RAM-/CPU-budget.
7. **Spelregler och grafik hålls åtskilda:** Kollisions-/attack-/fångstlogik ska vara densamma även när ett visuellt objekt inte visas under en enskild bildruta.
8. **Kvalitetsprov:** Bedöm flera rörliga bildsekvenser och senare verklig Atari/TV, inte bara stillbilder eller ett godtyckligt antal frame-droppar. Inga nya numeriska flimmertrösklar är beslutade.

## Praktisk konsekvens för framtida experiment

- Redovisa och jämför flimmernivå i minst två tillåtna strategier där det är tekniskt meningsfullt, inklusive påverkan på färger, CPU-cykler, RAM och spelbarhet.
- Tillåt tydligt flimmer om det är bästa realistiska avvägningen, men välj inte medvetet en mer flimrande lösning om ett likvärdigt mindre flimrande alternativ finns.
- Atari 2600-Defender är endast en referens för att synligt flimmer kan vara acceptabelt, **inte** ett mål eller en tekniskt fast gräns.

## Oförändrat projektläge

- PoC 2A är oberoende verifierad PASS i sitt statiska scope.
- Senast arkiverade status för PoC 2B vid detta beslut: utvecklar-PASS och MAIN II:s intagskontroll, oberoende verifiering väntar (status 16). Kontrollera senare verifiering innan nya statusuttalanden.
- O01 kvarstår. Ingen generell spelkernel, fysisk hårdvaruverifiering eller full dynamisk spelmotor har därmed godkänts.
- Ingen ny PoC, Steg 3, ROM-implementation eller cartridge-arkitektur auktoriseras genom detta dokument.

**Beslut 18 ändrar endast prioriteringen för flimmerreduktion och förtydligar beslut 17.**
