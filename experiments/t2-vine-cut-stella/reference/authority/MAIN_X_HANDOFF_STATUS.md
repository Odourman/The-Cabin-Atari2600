# THE CABIN – MAIN X → nästa MAIN: gransknings- och fortsättningsstatus

**Rapportdatum:** onsdag 11 november 2026, Europe/Stockholm. **Typ:** MAIN:s daterade överlämning och referensindex, **inte** nytt canonbeslut, ny spel-ROM eller oberoende verifiering.

## 1. Kontrollerad auktoritet

- Originalvägvisare `00_LAS_MIG_FORST_OCH_AUKTORITET.md`: senare **uttryckliga användar-/MAIN-beslut** före äldre motsägande originaltext; annars Master Spec v1.1 och audit 01–50. Utförd kod identifieras av exakt commit/ROM-hash, godkännande av separat oberoende VERIFICATION.
- Originalkällorna 00–07 är daterade 4 november. `04_AKTUELL_STATUS...` innehåller historisk Steg 1/2-status och får inte användas som live-status efter senare beslut.
- `THE_CABIN_NY_MAIN_KONTINUITET_2026-11-11.md` är en relevant tidigare kontinuitetsrapport, men har äldre formulering om tvåfärgade rankspetsar, som ersätts av **senare MAIN X-beslut**. Ändra inte denna originalrapport retroaktivt.
- Senaste bindande MAIN X-val redovisas separat i `MAIN_X_BESLUT_2026-11-11.md`.

## 2. Kontrollerade aktuella externa resurser

- Privat GitHub: https://github.com/Odourman/The-Cabin-Atari2600. `docs/CURRENT_STATUS.md` på `main` återger MAIN IV:s **7-novemberstatus**; `docs/canon/README.md` på `main` är originalmirror och tidigare visualbeslut; de är inte live-beslut om T2.
- [GitHub Issue #14](https://github.com/Odourman/The-Cabin-Atari2600/issues/14) är **öppen**, med T1/T1B/T2-delrapporter i kommentarer. [Issue #13](https://github.com/Odourman/The-Cabin-Atari2600/issues/13) gäller äldre 13A-4-kapacitetsutredning och är separat.
- Gemensam T2-analysgren: `analysis/mainx-t2-handoff-20261111`. Senast här **explicit kontrollerat** dokumentcommit: `c9cb90a3499dc2aed586c6627cdc53b8bb4ae976` (T2E-analys). Detta är **inte en officiell ROM-branch**. Kontrollera om grenen hunnit uppdateras innan du skriver dit.
- Den ursprungliga F6-prototypens oförändrade tekniska ankare: `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`. PoC #12-kod och rapport: `54a5f090a50b8eab7adfb1261380c18e5ea0cc0d`. PoC #12 full slutbedömning **BLOCKED** inom sitt scope.
- Google Drive huvudmapp: https://drive.google.com/drive/folders/1DQnlYNoR0VhLwJon9hPiSuycj85FYK0z. Ursprunglig Project Sources-mapp: https://drive.google.com/drive/folders/1iawY4f8Ci3M3URC8cqC3ohvFHcKyQDs4.

## 3. Historiska verifieringsgränser

- Steg 1 och Steg 2 har äldre **oberoende PASS inom statisk NTSC-grafik**. Dessa innebär inte att en dynamisk spelmotor är godkänd.
- 3A/3B/ALFA-1 och Door PoC1 har egna mer specifika gränser, tidigare dokumenterade på Drive och `docs/CURRENT_STATUS.md`. Deras avgränsade godkännanden får inte sammanblandas med ett färdigt spel.
- PoC #12:s experimentella F6 under 11 november hade avgränsade 262-scanline-resultat men lång rankkapning och stale `GirlBlock` blockerade full scope; **ingen oberoende fullspelsverifiering**.
- Denna MAIN X-session har enbart producerat **analys-/hostprototyper**, inte nya officiella ROMs.

## 4. T1–T2E, i rätt evidensnivå

| Leverans | Pinad källa | Fynd och status |
|---|---|---|
| T1 | `9523f98e2daec6708194f5776cb866d84db1ead1` | Gemensam golvdomän möjlig; all-state passage och slutlig maxlängd **INCONCLUSIVE**. Motexempel: okontrollerad rotåterväxt och gammal monsterjakt. |
| T1B | `06efcce65f5f665b5c4df3ce37ee93f6fa6a195b` | Villkorligt induktionsargument för geometriskt sammanhang under preliminära G1-villkor och bevarad sekventiell validering. 3 908 lokala spetsfall + fyra rotfall kontrollerade av utvecklaren; ingen full ROM-bevisning/Verification. |
| T2 ursprunglig host | `bce45de3f58972484cf50e00e860bde53ce24c23` | Packade 2-bitars riktningar, runlängder och logisk suffixkapning fungerar i valda hostfall. Naiva minnesupplägg ryms inte automatiskt. **PARTIAL.** |
| T2C | `8f76ee3133be6e4b8fffe9fa48c607c2306d815f` | 151 snitt i två G1-vittnen, upp till 36/54 kapade celler; upp till 15/31 ändrade unionbitmapbytes. Inte 6502 worst case. **PARTIAL.** |
| T2D | `27cf21ace424b694ffb83e5bf5fc115c6aff2a06` | Ny kandidathypotes: en delad unionbitmap räcker för ordning/ägarskap under G1:s enkla-kedja-invariant; hybrid 23 byte, uniform 44. 65 536 hosthändelser och 18 318 kapningar provades med positiva resultat. Ingen CPU-garanti. **VILLKORLIGT HOST-PASS.** |
| T2E | `c9cb90a3499dc2aed586c6627cdc53b8bb4ae976` | En specifik root→tip-bitmaprutin korrekt i 97 egenbyggda 6502-opkodsimuleringar men 2 620–8 361 modellerade cykler, över gamla VBLANK-referensen 1 984. Algoritmen **FAIL i detta prov**, T2 totalt **INCONCLUSIVE**. |

**T1B-modellvillkor är inte canon:** hybrid4x8/uniform4x4, H=12/V=16, 8×12 aktörer, vägg- och fönsterundantag, två okorsande enkla rotvägar; varje rotplacering och tillväxt måste kontrollera aktuell gemensam bitmap; två tillägg får inte samgodkännas mot stale snapshot. Inget av detta är bevisat implementerat i den gamla eller framtida F6-ROM:en. En full global BFS på 8 633 möjliga 8×12-positioner får inte smygas in som orealistisk runtime-metod; T1B:s analys anger lokalt geometriskt kontrakt.

**PoC #12 tidigare uppmätta cykler:** lång full VineLogic vid kapning 4 493–4 509 CPU-cykler, gamla VBlankTimer31-mätfönstret 31×64=1 984 timerkvanta. Detta är **äldre experiment**, inte T2D/T2E:s faktisk hardwaresiffror. I befintlig kod beräknas `GirlBlock`/`MonsterBlock` före suffixkapningen. En snabb längdtrunkering räcker alltså inte ensam för omedelbar bild- och kollisionskonsekvens.

## 5. Nästa rimliga analyssteg utan nytt beslut

Fortsätt **T2** med den minsta möjliga, **isolerade** jämförelsen mellan (a) bitmap-only med inkrementell/indexerad lokalisering och (b) packad riktningsväg/hybrid. Visa om inre ordning, suffixkapning, omberäknade raster-/kollisionsmasker, två samtidiga rankhändelser, grace och RIOT 128 bytes med reserverad stack och F6 bankutrymme fungerar samtidigt. Mät med en **verklig 6502-assembler/CPU-emulator** när tillgänglig; om verktygen saknas, kalla beräkningen MODELL och stanna vid INCONCLUSIVE. Använd långvärstafall, inte bara de längsta tidigare observerade RNG-/hostbanorna. Prioritera inga ytterligare designkompromisser före konkreta tekniska motbevis.

Monster-AI:s oförmåga att kringgå rankhinder är ett separat känt framtida problem; det är INTE tillstånd att implementera ny AI under T2. T3 grafik, T4 integrerad NTSC-budget och T5 senare ROM-PoC är **inte påbörjade eller auktoriserade att starta** av denna migration.

## 6. Automations och rollgränser

Automations har en **aktiv** uppgift `The Cabin – T2-analys`, ID `Automation_677ffe2674708191900d85d3f7710b37`, schema måndag/torsdag cirka 19:00 Europe/Stockholm, nästa planerade 12 november 2026 kl 19.00 vid kontrollen. Den nya chatten ska kontrollera den existerande uppgiften och INTE skapa dubblett. En aktiverad schemalagd uppgift är ingen garanti om T2-PASS eller automatiskt Codex-körning.

- **MAIN**: beslut, scope, evidensgranskning, prioritet.
- **ROM DEVELOPMENT/Codex**: kod/experiment bara inom separat uttryckligen godkänt scope. T2 här = analys, inte ny spel-ROM.
- **GRAPHICS**: visuella förslag, inte promotion.
- **VERIFICATION II**: oberoende bevis, aldrig utvecklarens egen självgodkännande.

## 7. Kända migrationsbegränsningar

Paketet innehåller byteidentiska åtta lokala originalkällor och de T2-arkiv som faktiskt fanns tillgängliga. Stora originalarkivet från MAIN IX innehåller 660 filer, men innehåller **inte T1/T1B**. Originala T1 och T1B *rapport-/bevisfiler finns på privat GitHub på pinade commits*; kompletta T1/T1B-analys-ZIP:ar ingår **inte** här och är angivna separat med originallänkar och hash i `06_KALLANKARE_OCH_FJARRFILER/REMOTE_EVIDENCE.md`. Ingen byteverifiering av dessa GitHub-binära ZIP:ar gjordes i denna migration. Alla Drive-uppladdningar ska verifieras med connector-metadata; manifestet verifierar den **lokalt producerade** migrations-ZIP:en.

## 8. Stoppgrind

Ingen förändring av `main`, ingen tyst ny canon/mapper, ingen ny fullspels-ROM, ingen T3/T4/T5, ingen merge/promotion och inget oberoende Verification-PASS. Ny MAIN ska fortsätta T2-analysen och bara fråga användaren när formell auktoritet/ny gameplaydesign faktiskt behövs.
