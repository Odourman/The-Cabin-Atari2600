# THE CABIN – MAIN III | Beslut 48 – Isolerad utvecklings-PoC för visuell P0 + fyra dörrtillstånd

Datum: 2026-11-06. **SEPARAT EXPLICIT AUKTORISATION, ENBART FÖR ISOLERAD EXPERIMENT-ROM/UTVECKLARPROV. INTE STEG 3C OCH INTE PROMOTION.**

## Beslutsgrund

Användaren har tidigare givit MAIN III mandat att följa dess rekommendationer självständigt tills verklig användarmedverkan behövs. MAIN III har med beslut 45 och 46 avgränsat read-only förstudie och grafikkandidater. Det frysta 3B-källträdet och SHA256-identiteten bevaras enligt status 41/44, och GRAPHICS levererar enligt beslut 47 fyra spårbara v0.2-bilder, varav stängd/stängd pixelmatchar 3B:s exakta bakgrund.

För att få **ny teknisk evidens utan att godkänna olöst 3B-reset** tillåts nu en ***separat och isolerad teknisk PoC*** på experimentgren. R2 har separat PASS på normal GAME RESET, medan historisk fyrpixelsavvikelse och O01 inte är förklarade. PoC-resultat får inte användas för att neutralisera dessa frågor.

## Begränsat godkänt delmål – D-P0-DOOR-POC1

1. Skapa **en separat GitHub-experimentgren** från en identifierad 3B-baslinje, t.ex. `experiment/d-p0-door-poc1`. Kopiera källorna till `experiments/d-p0-door-poc1/`, **ändra aldrig** `baselines/step3a`, `baselines/step3b`, referens-ROM:arna, `source_sha256_manifest.json`, AGENTS.md eller spelcanon. Ingen merge till `main` utan senare eget beslut.
2. Skapa högst **en 4 KB NTSC-kandidat-ROM**, som förblir experiment. Målet är att vid oförändrat rum och oförändrad P0-flickrörelse/gånganimation visa **fyra oberoende dörrkombinationer** i samma tekniska raster: CC, OC, CO, OO.
3. Öppet/stängt är **endast grafiskt testtillstånd**. Ingen riktig dörrtimer, beröringsstängning, monsterspawn, dörrpassage, ny kollisionsyta, yxa, monster, dynamiska rankor, HUD eller ljud. PoC-flickan ska kunna röra sig som i 3B, med bibehållna tidigare testbara beteenden.
4. Använd en **deterministisk testsekvens** som växlar genom de fyra lägena och låter joystick röra flickan oberoende av dörrval. Dokumentera längd/ordning/återställning och tillståndsindikator i debugger-RAM eller logg. Lägg inte till gameplaybetydelse; om sekvensen inte kan göras utan oavsiktligt gameplay-/timingintrång: STOPP och rapportera BLOCKED.
5. Visuella testkandidater är **endast** v0.2-`hinge`-familjen från status 47 plus MAIN III:s statiskt härledda P0-sammansättningar. Lås inga nya färger eller ändrade gångjärn för bekvämlighet. Öppna blad inåt, väst med södra gångjärnet och öst med norra. P2X-rankfamiljen är en historisk referens, **inte** en begäran om rankimplementation.
6. 4 KB/NTSC, ingen mapper/Superchip, inga nya spelregler eller kompromisser i dörrmaskens eller P0:s pixlar. Om CPU-/TIA-deadlines, färger, RAM/stack, WSync eller ROM-layout inte klaras, rapportera med verkliga bevis som FAIL/BLOCKED, föreslå alternativ men implementera inte annat scope tyst.

## Utvecklarbevis och stoppsignaler

- Ren DASM 2.20.14.1-kompilering. Redovisa exakt GitHub base/head commit, branch, källfiler, byggkommandon, 4096-byte ROM/SHA256, list/sym, koll på frysta baslinjer och eventuell konfigurationsversion.
- Faktiska CPU/TIA-spår av PF1 båda halvor i dörrband y87–104, COLUPF/GRP0/WSYNC och kombinationsväxlingar: 262 NTSC-rader, 19 912 CPU-cykler per normal full period, kontroll av horizontal deadline och pixelstatus, ändringar endast inom respektive mask exklusive P0:s förgrundspixlar.
- Testa alla fyra tillstånd vid centrum och väst/öst-väggnära position med P0 Idle, samt åtminstone gångpose och riktningsväxling över dörrbandet. Frysta bildförväntningar har 0/208/208/416 rent bakgrundsskifte och kan ha färre **synliga** förändringar när P0 täcker dörrmaskpixlar.
- Bibehåll Steg 3B:s rörelseprofil, väggstopp, stabil bild och normal F2/GAME RESET enligt befintliga regler; debugger-reset och O01 redovisas som öppna, inte automatiskt fixade.
- Leverera endast utvecklar-PASS/FAIL/BLOCKED, inte oberoende godkännande. **Ingen release, ingen main-merge, ingen officiell Steg 3C.** Ingen ytterligare implementation efter PoC1 förrän separat MAIN III-beslut.

## Överlämning av råfiler

Alla filer för andra chattar skall finnas på Google Drive med verifierad direktadress och SHA-256. Codex saknar hittills Drive-anslutning. Om den saknas även nu: spara källor, experiment-ROM (4 KB), kommandon, binära provbilder, diagnosloggar och hashmanifest på **separat GitHub-experimentgren**, samt skriftlig full rapport i repositoryt och i Codex-svaret. Redovisa **exakta GitHub-commit och repositoryfiladresser** och skapa draft PR **endast för granskning**. MAIN III kan då hämta bytes, ladda upp det fullständiga originalbevispaketet på Drive och verifiera innan överlämning till VERIFICATION II. Inga lokala `/workspace`-sökvägar som enda åtkomst.

Codex skall också ge direkta Google Drive-adresser till alla original och eventuella kompletterande underlag som behövs. Om något källmaterial inte kan öppnas, stoppa och redovisa blockeraren. Codex får förbereda underlag men inte besluta nya sprites, dörrregler eller godkännandestatus.

**STOPP → MAIN III med utvecklarleverans. VERIFICATION II beställs först efter separat MAIN-mottagningsbeslut.**
