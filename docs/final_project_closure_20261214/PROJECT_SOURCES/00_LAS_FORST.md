# THE CABIN – Läs först

**Revision 2026-12-14.** Gäller fryst HUMAN PLAYTEST VII / VVC B. Dokumentationsuppdatering, inte ROM-ändring eller produktpromotion.

## Aktuell auktoritet
Spelutvecklingen är avslutad. Användaren är nöjd med spelet. Exakt fryst slutkandidat: NTSC F6, 16 384 byte, SHA-256 `9d7f3ebf9e6189a15430502c1bee07e1c202360a818edf1562fc47d281d3049d`. [ROM](https://drive.google.com/file/d/1vPBwiQsCQGbr8rvABikb9D6tex9Y9lon/view). Ingen merge, release/publicering, PAL, H6, optimering eller ny implementation utan separat uttryckligt användarmandat. Dokumentationsuppdateringen öppnar inga grindar.

1. Senare uttryckligt användarbeslut styr den fråga det ändrar. MAIN avgränsar och adjudicerar, men får inte automatiskt upphäva bindande tekniska krav.
2. Denna aktuella uppsättning 00–07 ersätter arbetsrevisionen 2026-11-12. De tidigare filerna bevaras som historik, inte aktiva instruktioner. 01 och 02 beskriver aktuella spelbeslut och versionsbunden implementation; 04 beskriver status och grindar.
3. Fryst källcommit och ROM-hash identifierar exakt kandidat; verifieringens mätningar gäller sitt scope. Se 07 för permanenta källor. Om källor motsäger varandra, ange konflikten och kontrollera originalet. Memory är inte projektauktoritet.
4. Research, GRAPHICS, HEALTH och VIDEO STRESS är rådgivande. ROM DEVELOPMENT implementerar endast auktoriserat scope. VERIFICATION är oberoende.

## Läsordning
00 först; 01 canon, 02 beslut, 03 öppna risker, 04 aktuell status, 05 tekniska lärdomar, 06 roller, 07 källregister. Kontrollera GitHub och Drive via anslutna verktyg. Använd aktuell gemensam ATARI2600 TOOLCHAIN vid nya native-prov; kräv faktisk SMOKE_PASS. Inga nya ROM-testkampanjer för ren arkivering.

**Viktigt:** Fryst slutkandidat är inte synonymt med ovillkorlig teknisk PASS eller formellt släppt produkt. Diagnostisk VBLANK-budget FAIL kvarstår; fysisk Atari 2600 är inte testad.
