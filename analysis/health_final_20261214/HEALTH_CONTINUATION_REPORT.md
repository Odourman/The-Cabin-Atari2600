# THE CABIN – HEALTH FINAL, återupptaget arbete

2026-12-14 | PARTIAL / FULL AUDIT NOT COMPLETE / NO PROMOTION / NO IMPLEMENTATION.

## Resultat

Den tidigare Xvfb-blockeraren har kringgåtts i GitHub Actions med användarens godkända toolchain, oförändrat gemensamt hjälpskript och en hostadapter för X11-bildfångst. Ny faktisk SMOKE_PASS. Två rena build-kataloger har skapats från separata källkopior med katalogregenerering. Båda producerar exakt 16 384 bytes ROM SHA-256 9d7f3ebf9e6189a15430502c1bee07e1c202360a818edf1562fc47d281d3049d. Se BUILD_REPRODUCIBILITY.md för metod och begränsning om kvarvarande historiska build2-kataloger. Ingen produktion eller ursprunglig ROM har ändrats.

Ny isolerad värdmodellkontroll: ClockTick för samtliga 360 000 giltiga kombinationer av MM:SS och bildrutefas, och 120 000 valda SaveBest-fall, gav förväntat resultat. Resetens minnesnollställningsslinga och den regenererade katalogens 16 vägar har också analyserats inom begränsade modeller. Detta är inte helspelstester eller universell hårdvarubevisning.

Nya avgränsade Stella full-observerbanor i CI: 2400 frames vardera, 2397 levande, Normal respektive Expert. Läge kontrollerades i SWCHB och RAM. VB/OS maxima 2164/1425 och 2166/1058; inga observerade budget- eller mogna rasteravvikelser i dessa körningar. Data inkluderar två monster, rankor och svingar men räcker inte för universella slutsatser. Se NATIVE_DIRECTED.md.

Inget nytt konkret fel i spelets beteende har fastställts. Två underhållsfynd gäller föråldrade/tvetydiga kommentarer. En begränsning i det tidigare rörelseanalysverktyget reproducerades med en otillåten diagnostisk ranklängd, men ett separat invariantverktyg granskar längden och ingen faktisk spelskada eller felaktig tidigare helhetsbedömning har visats. En felkonfigurerad första native-jämförelse fångades, förklarades och sparades som negativ evidens.

## Status per område

| Område | Status i detta arbete | Skäl |
|---|---|---|
| ROM-integritet | PASS inom kontrollerad period | Lokal SHA före/efter och två matchande CI-byggen. |
| Byggreproducerbarhet | SCOPED PASS | Två kataloggenererande isolerade byggen i en CI-miljö; bygg2-restfiler finns men används inte av inspekterade scripts. |
| Källkodshälsa / dead code | PARTIAL | Inventering och kommentarer granskade; ingen fullständig kontrollflödes- eller livslängdsanalys. |
| Spelmekanik | PARTIAL | Klocka, rekord och katalog begränsat testade; full attack-/monster-/rankmodell återstår. |
| RAM / stack / bank | PARTIAL | 128-adress- och bytekartor samt textreferenser; livslängd, stackmax och hela busstrafiken ej bevisade. |
| Grafik / ljud | NOT VERIFIED här | Råa frames och PCM finns; ingen ny fullständig självständig granskning. |
| Uppstart / omstart | PARTIAL | Resetens rensningsslinga undersökt med värdmodell; RESET/SELECT/FIRE över alla övergångar ej genomtestade här. |
| Lång drift | PARTIAL | Klockrutin uttömmande över giltig lokal domän; långvarigt helspel inte nyttestat. |
| Naturlig timing | SCOPED PASS | Tidigare omfattande prov samt två nya korta banor; ingen global gräns. |
| Kompatibel diagnostisk timing | FAIL | Tidigare verifierat 2629 > 2600; inte omklassificerat. |
| Universell WCET | NOT VERIFIED | Inget fullständigt nåbarhets- eller tidsbevis. |
| Fysisk hårdvarukompatibilitet | NOT VERIFIED | Ingen fysisk konsol använd. |
| Städning och teknisk skuld | PARTIAL | Två kommentarer, verktygsbegränsning; inga säkra binärborttagningar bevisade. |
| Kvarstående fel | PARTIAL | Känd diagnostisk budgetavvikelse; övrig sökning ofullständig. |
| Rekommenderat ROM-arbete | DOCUMENT ONLY / FURTHER EVIDENCE REQUIRED | Bevara fryst ROM; inga nya ändringar är motiverade av de genomförda proven. |

## Frågor som inte kan besvaras slutligt

Arbetet kan ännu inte avgöra om det finns latent RAM-korruption, oavsiktlig stackrisk, andra bankväxlingsvägar, genuint död kod/data, andra riskfyllda guards, tidigare okända sena timingtoppar, naturligt permanent inlåsning, omstarts- eller modebytesfel, långtidseffekter i helspelet eller förbisedda grafik- och ljudfel. Flera av dessa områden har tidigare scoped evidens, men har inte genomgått den fullständiga granskning som arbetsordern kräver. Se COVERAGE_MATRIX och RECOMMENDATIONS_TO_MAIN för återstående moment.

ROM-kartan summerar till 16 384 byte utan dubbelräkning men 470 bytes kategoriseras uttryckligen som okända. Den omfattar listningsklass, inte fullständig bevisad funktion. RAM-kartan har 128 rader men är en basadresskarta; indexområden och liveness återstår. Dessa filer får inte misstas för färdiga fullständiga analyser.

Den föreskrivna fullständiga slutleveransen har inte uppnåtts. Det finns fortfarande genomförbart analys- och testarbete; denna rapport får inte användas som ett påstående att alla genomförbara granskningsområden är uttömda.
