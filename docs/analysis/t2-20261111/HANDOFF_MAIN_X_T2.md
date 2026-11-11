# THE CABIN – MAIN X → CODEX / T2: Rankrepresentation och atomär suffixkapning (ANALYS ENBART)

Datum: 2026-11-11.
Status: **MAIN X godkänner fortsatt teknisk analys T2 inom tidigare arbetsorder**, efter granskning av T1B. Detta dokument är **inte** en ROM-implementationsauktorisation eller ett designbeslut om nya numeriska värden. Uppdraget startar inte Codex automatiskt.

## Auktoritet och exakta källor
1. Användarens senare explicita designbeslut i MAIN X (rankor enfärgade; samma spetsutseende; bara spetsen fångar; två spetsar alltid synliga; flimmer för kroppar/monster tillåtet; två monster behålls; hela tillåtna gemensamma golvytan med generösa avstånd; omedelbar suffixkapning; F6 före F6SC).
2. Officiell Master Spec v1.1, audit 1–50, 9 november rankkomplettering. Se källlänkar i befintlig [samlad arbetsorder](https://github.com/Odourman/The-Cabin-Atari2600/blob/debc8b4ebfdc7781d870de8800c23c245279360f/docs/analysis/MAIN_X_INTEGRERAD_GENOMFORBARHET_2026-11-11.md). Senare uttryckligt beslut trumfar äldre motsägelse.
3. T1: [REPORT](https://github.com/Odourman/The-Cabin-Atari2600/blob/9523f98e2daec6708194f5776cb866d84db1ead1/docs/analysis/t1-20261111/REPORT_MAIN_X_T1.md), commit `9523f98e2daec6708194f5776cb866d84db1ead1`.
4. T1B: [REPORT](https://github.com/Odourman/The-Cabin-Atari2600/blob/06efcce65f5f665b5c4df3ce37ee93f6fa6a195b/docs/analysis/t1b-20261111/REPORT_MAIN_X_T1B.md), [PROOF](https://github.com/Odourman/The-Cabin-Atari2600/blob/06efcce65f5f665b5c4df3ce37ee93f6fa6a195b/docs/analysis/t1b-20261111/PROOF.md), commit `06efcce65f5f665b5c4df3ce37ee93f6fa6a195b`, levererad T1B ZIP SHA256 `9a2e553a18173bdb7bca4d8d030c420ff83e5e3268a64e7670c366dbbb25667d`. Bevisvillkoren G1 gäller en hostmodell, inte befintlig ROM.
5. Teknisk ursprungskod `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`; äldre PoC #12 `54a5f090a50b8eab7adfb1261380c18e5ea0cc0d`. Äldre [Issue #13](https://github.com/Odourman/The-Cabin-Atari2600/issues/13) är ett *annat* begränsat tvåregionsproblem; återanvänd relevanta insikter men anta INTE att dess längdbounds eller postantal gäller den nya gemensamma kartan.

## MAIN X:s T1B-grind
- **T1B levererad och användbar som villkorlig geometrisk analys**: vid preliminär `hybrid4x8`, H=12/V=16 i pixlar, logiska 8×12-aktörer, två enkla ordnade rotvägar, kontrollerad rot/återväxt och varje tillägg validerat mot aktuellt logiskt tillstånd, anger rapporten allhistorie-sammanhang via induktion. 3 908 tillväxtfall och fyra rotfall kontrollerades för två modeller. Separat oberoende Verification har **inte** godkänt beviset.
- Direkt portning av gammal *okontrollerad* rotåterväxt och *stale snapshot*-dubbelacceptans kan dela spelplanen.
- Gammal monsterjakt kan fastna trots en fri väg; **det är inte en T2-implementation av monsterstyrning**.
- **Preliminära testvärden är INTE canon**. Inga numeriska avstånd eller cellstorlekar får göras bindande utan huvudbeslut och relevant source-uppdatering.

## Exakt T2-uppdrag och ordning
**T2.1 – Förlustfria kandidater för två rankor på gemensam karta.** Jämför minst: tät union-/ägarskapsbitmap med förlustfri ordning, packad stegsekvens/riktningskodning, run-/segmentkedja, och hybrid med bitmap/cache. För varje kandidat: exakt semantik för rankägarskap, ordning root→tip, omväxlande två rankor, rot borttagen/återväxt, 90°-svängar, godtyckligt lagliga prefix/suffix; ingen tyst maxlängd eller maxsväng.

**T2.2 – Mätbar kapning i en logisk uppdatering.** Skissa körbar hostalgoritm som för varje slagen rankcell tar bort *träffcell och allt distalt suffix* innan någon render- eller kollisionstolkning får se ett mellantillstånd. Båda rankorna har varsin spetsposition och grace/timer. Förklara tydligt hur underlag för GirlBlock, MonsterBlock, renderbitmaps, aktiv spets, och cached data invalidieras eller räknas om. Bevara monsterprioritet och 3 separata FIRE-kanter, men implementera inte spelbeteende.

**T2.3 – Geometri och serialisering.** Använd **G1** som preliminärt kontrollkontrakt även för tom rot och återväxt, fönsterundantag endast mot egen vägg och inte andra rankan, samt sekventiellt tillstånd när båda rankor försöker växa under samma uppdatering. Tillåt två tillväxter om båda passerar efter den första uppdateringen. Analysera känslighet för olika ännu icke godkända geometrier (minst `hybrid4x8 H12/V16` och `uniform4x4 H12/V16`); dokumentera antaganden och kontrollera att kandidaten inte smyger in längd-/region-/svängbegränsningar.

**T2.4 – RAM, ROM och värstafall.** För varje kandidat: exakt RIOT-bytefördelning med stackreservation (8 byte i befintlig F6), metadata, caches och scratch, minnesöverlapp/livstid, realistisk ROM-kodstorlek eller markerat estimat. Skilj host Python-tid från faktisk 6502-CPU-cykelvärdering och TIA-raster. Beräkna parametrisk övre kostnad eller ange varför worst-case ännu är obevisat; adversariala långa/slangformade vägar och dubbla samtidiga händelser, inte bara korta RNG-spår. **F6 först**; redovisa **F6SC som villkorad reservkalkyl**, inte beslut om mapper eller kodändring. Extra RAM hjälper inte CPU-budget automatiskt.

**T2.5 – Falsifiering och leveransgrind.** Leverera hostprototyper eller beräkningar *endast inom analysmapp*, adversariala tester som skiljer path-ägare/ordning, kapning vid rot/mitten/spets, två samtidiga tillväxter och kapningar, när ny rot väntar, när båda spetsarna delar Y och under 2–3 s grace. Redovisa matematisk korrekthet skilt från uppskattade/mätta 6502-cykler och faktisk full ROM-timing. Märk varje del `PASS`, `FAIL`, `INCONCLUSIVE` och exakt giltighetsområde; prioritera det billigaste förlustfria alternativet med tydlig worst-case. Om allt faller, redovisa blockeraren utan att föreslå automatisk kanonkompromiss.

**Analysera, inte implementera.** Ingen förändring i `src/`, inga binärer som utger sig för ny spel-ROM, inga ändringar av `main`, ingen merge, promotion, ny game rule, ny meter eller F6SC-implementation. Inga T3–T5-uppgifter påbörjas; monster-AI kan dokumenteras som beroende men får inte implementeras i T2. Ingen oberoende Verification-PASS.

## Leverans
Ny isolerad analysgren utifrån en känd oförändrad källa; versionerad rapport, evidens/testprogram, kommandon, resultaten och filhashar samt exakt commit-SHA och tydligt käll-/antaganderegister. Codex ska verifiera sin faktiska åtkomst till GitHub, bifogade källkopior och externa verktyg före antaganden. Använd denna vanliga Git-fil som primär handoff om issue-API ger 403.

**STOPP efter T2 och återrapport till MAIN X.**
