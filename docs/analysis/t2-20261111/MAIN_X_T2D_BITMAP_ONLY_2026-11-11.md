# THE CABIN – MAIN X / T2D: bitmap-only analys (2026-11-11)

**Status: VILLKORLIGT HOST-PASS FÖR REPRESENTATION, T2 TOTALT INCONCLUSIVE.** Endast research/analys. Ingen ny spelkod, ROM, mapper, merge/promotion eller oberoende Verification.

## Fullständig evidens
- [Komplett reproducerbart ZIP på Google Drive](https://drive.google.com/file/d/1RqEIBYZHnT9l7VyqikBxn-CmIn5-2_uX/view?usp=drivesdk): 17 963 bytes; lokal SHA-256 `40880b85a9e25af3ceb74a2e6f0a9e3bd37eeecbdb72d3dbe5b291bfc586585d`. Metadata läst tillbaka efter uppladdning. ZIP-bytarna är inte separat nedladdade och hashade från Drive.
- Innehåller `REPORT_MAIN_X_T2D_BITMAP_ONLY.md`, `bitmap_only_probe.py`, `BITMAP_ONLY_RESULTS.json`, `REPRODUCE.md`, `SHA256SUMS`.
- Färsk uppackning och lokal omkörning gav byteidentiskt JSON och godkända manifesthashar.
- T2-handoff commit `a1516e76fd8ea60f5164636b0d69aa11429360ac`; T1 `9523f98e2daec6708194f5776cb866d84db1ead1`; T1B `06efcce65f5f665b5c4df3ce37ee93f6fa6a195b`; F6-bas `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`; T2C delresultat `8f76ee3133be6e4b8fffe9fa48c607c2306d815f`.

## Ny hypotes och avgränsning
Under T1B:s provisoriska G1-clearance H=12/V=16 och simple rooted paths kan varje godkänd ny cell ha **endast en kardinal upptagen granne, sin förälder**. Därför är varje ranka en enkel kedja, och båda får separata komponenter förankrade i var sin kända rot. Deras root→tip-ordning, ägarskap och spets kan **rekonstrueras ur en ENDA union-occupancybitmap utan separat lagrad riktningssekvens, ordningslista eller ägarbitmap**. Endast villkorligt; occupancybitmap **garanterar inte i sig** att clearancen bevaras. Root-återväxt och dubbla tillväxter ska kontrolleras mot aktuell union som i T1B.

Ett nytt deterministiskt lokalt certifikat prövade 1 332/2 588 möjliga tillägg för hybrid/uniform och 3 664/7 320 andra kardinala grannar, varav **0** kunde ligga upptagen vid godkänd tillväxt. Det stöder induktionsinvarianten men är inte full global tillståndsenumerering, formellt maskinbevis eller ROM-verifiering.

## Minneskalkyl, ej komplett implementation
- Hybrid4x8 (ej canon): 338 rutnätsceller, **184 testtillåtna positioner** med 2 övre rotrader+9×20 normalceller+2 nedre, kompakt unionbitmap **23 byte**.
- Uniform4x4 (ej canon): 650 rutnätsceller, **348 testtillåtna**, kompakt unionbitmap **44 byte**.
- F6-bas har 120 variabelbyte med 30 byte gamla VineMap, och åtta reserverade stackbyte. **Raw hybrid exempel:** 90 övriga bytes + 23 map + 8 stack = **121 av 128 byte**, 7 bytes innan nya scratch, kompletterad grace/cache, bank-/stackanalys. Detta bevisar INTE en fungerande F6-layout. Uniform motsvarande 142 byte och ryms inte med oförändrade andra 90 bytes.
- Kod- och cykelkostnaden för indexering och grannvandring är ännu obekant; ROM-bank2 hade mycket begränsat utrymme i äldre PoC. Inga mapperval gjorda.

## Nya faktiskt körda hostkontroller
- 128 deterministiska frön × 256 händelser = **32 768 per karta**, sammanlagt **65 536**; 9 160/9 158 logiska suffixkapningar.
- Bitmap-only-dekodning jämfördes med två oberoende ordnade referensvägar efter varje händelse.
- 32 längre greedystressförlopp × 500 händelser per karta; längsta observerade kombinerade vägar 67/98 celler (INTE bevisade maxvärden), följda av kapning vid samtliga 67/98 cellpositioner. Värsta observerade rensade suffix 49/77 och upp till 268/392 *logiska grannkandidater*, INTE CPU-cykler.
- T1:s två-ranks-vittne: alla 30 cutpositioner och 960 efterkapningsfrågor mot direkt 8×12 AABB-collision gav identiskt occupancyresultat. Kontrollkartor med gren och rotlös cell avvisades.
- Samtliga lokala hostkontroller PASS. Ingen py65, DASM, Stella eller full NTSC-ROM körd för den nya kandidaten.

## Kritisk fråga för fortsatt T2
Det finns nu en **minnesmässigt lovande kandidat** för hybridtestgeometrin som saknar extra riktning/ägarskapsbytes. Men de många bitmapuppslagen under root→tip-traversering kan kosta mer CPU än den äldre misslyckade metoden. En isolerad assemblerad 6502-benchmark måste mäta **index, hitta träffcell, suffixbit-rensning, färska GirlBlock/MonsterBlock, tip/grace, samtidig dubbelväxt/dubbelkapning och faktisk samma-frame-rasterkoherens**, med stack och bankstorlekar, före T2-PASS.

**Rekommendation:** Granska denna bit-only-idé i samma CPU-analys som tidigare packad-riktning-kandidat. Bevisa/falsifiera hastighet med en faktisk 6502-lösning, inte Python-hastighet. Fortsätt endast T2; ingen T3–T5 eller ny ROM. Ingen ändring av spelregler eller lock-in av H/V eller cellindelning.

**STOPP efter denna T2D-delrapport, T2 fortfarande öppen.**
