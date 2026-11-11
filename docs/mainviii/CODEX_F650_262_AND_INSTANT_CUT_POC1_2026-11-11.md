# THE CABIN — MAIN VIII → ROM DEVELOPMENT / CODEX
## F650-262 + omedelbar rankkapning, isolerad genomförbarhets-PoC 1

**Datum:** 2026-11-11, Europe/Stockholm.
**Auktorisation:** Användaren godkände MAIN VIII:s avgränsade utvecklingsförslag uttryckligen ("Jag godkänner"). MAIN VIII beslut 01. GitHub-ärende #12. **Detta är en arbetsorder för exakt den isolerade PoC:n, inte godkännande av full integration, merge eller promotion.**
**Dokumentets status:** Git-läsbar uppdragskopia för Codex, framställd av MAIN VIII efter aktiv Drive-/GitHub-kontroll. Normativa original och senare explicita beslut har företräde vid tvist.

### 1. FAKTISKT KODANKARE — VERIFIERA FÖRST

Privat repository: `Odourman/The-Cabin-Atari2600`.
- Officiell `main`: `d960f90e19856afa6fabea21fd90f397ac63194d` (ingen F6-promotion).
- Gammal pinad F6 med senare beslutad monsterstart: `experiment/mainvi-monster-start-1s-5to10s-20261108` @ `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`; 16 384 bytes F6/NTSC; SHA-256 `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`.
- **Direkt förälder och teknisk bas för den här PoC:n:** `experiment/mainvii-f650-hstrip-feasibility-20261110` @ `62375c84e6ea4d8afe3cf1fac73201e4a79dbf11`; byggd ROM SHA-256 `9fbabc43bacc35f0383e41559eb9cc39010bbcfdcb90fae7ebb9bffbbd0b84f0`.
- **Arbetsgren skapad av MAIN VIII:** `experiment/mainviii-f650-instantcut-feasibility-20261111`. Grenen skapades från exakt `62375c84...` och innehåller denna enda uppdragsfil innan Codex tar vid. Inga ändringar i assembler eller speldata har gjorts vid överlämningen.
- Fryst gammal Steg 3A/3B, F8-ALFA-1 (draft PR #11), dörr-PoC (draft PR #9) och officiell main ska lämnas orörda.

**Läsordning:** den här uppdragsfilen, `AGENTS.md`, `experiments/alpha1-two-monsters/{README.md,build.sh,src/main.asm,src/vines.inc,src/combat.inc,src/generate.py,src/raster.py,src/ram.inc}`, befintliga `ci/f650_hstrip_cpu_equivalence.py` och `.github/workflows/mainvii-f650-hstrip-feasibility.yml`. Därefter originalcanon och senare beslut på Drive. Läs även MAIN VIII:s överlämning och 10-novemberstudiens kostnads- och metodgränser.

### 2. BEFINTLIGA RESULTAT ATT UTGÅ FRÅN, INTE GÖRA OM SOM NYA

GitHub Actions **#42854864499** (slutligt `success` inom sin BEGRÄNSADE scope):
https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42854864499
- 39 240 / 39 240 CPU-differensfall PASS för testade `DirStrip`-returer med HStrip-optimering.
- 700 vs 700 frames från instrumenterad Stella 6.7.1, låst `PACHINKO_CASE=POP_AGGRESSIVE`, `PACHINKO_SEED=2026111007`, `PACHINKO_DIAG_BOOT_RAND=180`: **0 world-state-mismatches** när scanlinefältet undantas.
- Ursprungligt f650 **268** rader, HStrip-kandidat f650 **264**. Slutgrind `F650_262_NOT_MET`. Workflow `success` är **inte** final 262-PASS eller oberoende Verification.
- Både de befintliga original- och kandidat-ROM:arna byggdes med DASM; rapporterade SHA ovan.

Tidigare reproducerad rotorsak i den **ursprungliga** F6-ROM:en:
https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42840384590
- Flickan frigörs efter tredje giltiga FIRE vid f649; f650 tar 268 rader.
- Fyra rörelsekollisionssökningar efter frigörelse: **+1 079 CPU-cykler**.
- `RetractStep`: **760 cykler**, där 601 går till två `FindNeighbour` med mellanarbete.
- VBlank `cmp #6` tillåter en för dyr retraktionsrutin vid för liten återstående tid. Netto **456 cykler = 6 extra rader** efter kompenserat bortfall av väntan.
- Kontroll utan tredje FIRE ger 262. Diagnosen är reproducerad för den instrumenterade fixturen, inte universell naturlig boot.
- Den snabbare HStrip-rutinen förbättrar f650 men löser inte grundkontraktet.

### 3. BINDANDE CANON — DET SOM FÅR INTE KOMPROMISSAS

Original: svenska Master Spec v1.1 + beslutsaudit fråga 1–50 och 9-novembertillägget:
- https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view
- https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view
- https://docs.google.com/document/d/1IFQUsFNPV9oKLKe5TxQwqAt1_zOHEQhqMAAJaFarSNE/edit

Det finns exakt två självständiga rankor från svarta fönster i övre och nedre väggen, mycket långsam huvudsakligen rak tillväxt med enstaka 90-graderssvängar. Ingen förgrening eller godtyckligt kort maxlängd som tyst gameplay-regel. Rankkroppen blockerar både flicka och monster. Endast aktiv spets får fånga. Monster prioriteras före ranka för enstaka yxträff.

**Efter ett giltigt yxhugg på en fri ranka, eller frigörelse efter tre SEPARATA giltiga FIRE-kanter:** den TRÄFFADE cellen och ALLA distala celler mot den gamla spetsen ska försvinna ur **både rendering och kollisions-/fångstlogik samma speluppdatering, före synligt raster**; kvarvarande rotprefix fortsätter blockera. Ingen senare sopning av PF-bitmap får påstås vara omedelbar.
Ny spets är samma mörkgröna färg som kroppen och **ofarlig i cirka 2–3 sekunder**; övergår sedan i exakt samma frame till ljusgrön OCH fångande och får därefter börja växa igen. Mörkgrön = aldrig fångst; ljusgrön = verklig aktiv fångstrisk. Den andra rankan förblir oberoende. Ingen oavsiktlig global `Grace` får göra en synlig ljusgrön annan spets ofarlig.

Senare användarbeslut 8 november: första monster cirka 1s från slumpad dörr, andra cirka 5–10s från andra dörren; äldre post-kill-respawn ändras inte. Ingen ändring inom detta PoC-scope.

### 4. EXAKT GODKÄNT CODEX-UPPDRAG

Utför en isolerad teknisk implementation/test-PoC inom den nya arbetsgrenen, inte i main:

**P0 — Frys och replikera.** Kontrollera anfader-SHA och exakta byggen, ROM-SHA, 6507/TIA/RIOT och Pachinko-fixtur. Reproducera 700-frame baseline och 264-radersscenariot med egen mätbar logg. Det gamla F650-workflowets `push`-filter gäller bara MAIN VII-grenen och kräver nytt avgränsat CI-upplägg för din gren. Återanvänd befintliga testskript under tydlig versionskontroll och utan att manipulera gamla bevis.

**P1 — Timing till 262.** Implementera den minsta mätbart korrekta förbättring som gör den aktuella f650-reproduktionen till **262 skanningsrader**, utan skillnad i avsedda spelvärden och utan att skjuta upp korrekt spelhandling. Bevisa byteidentitet för oförändrat spelstate, testa gränspositioner/båda monster och differential-CPU för ändrade rörlighetsmasker. Att enbart höja `cmp #6` för att tysta felet är **inte** en lösning.

**P2 — Omedelbar logisk och synlig kapning, högst två alternativ.** Prova och jämför maximalt två konkreta representationer för rot→spets och rankägarskap. Hantera närliggande parallella segment med flera grannar och båda rankors celler. Visa med riktig 6502-kod och samma ROM att hela suffixet försvinner i samma update ur `VineMap`-motsvarighet, logiska hinder, infångning och bild. Mät worst-case legal path/cut och känn igen framtida passage över nuvarande glapp y86–105 **utan att här auktorisera den fulla kartintegrationen**.

**P3 — Återhämtnings-/färgkontrakt.** Pröva ett gemensamt *per-ranka* state som styr `CaptureCheck`, render-färg i `combat.inc/ShowTip` och färgförberedelsen i `main.asm/AfterVines/SaveTipInk`. Kontrollera första, sista och övergångsframe samt andra rankans aktiva risk och oberoende tillväxt. Mät faktisk P1-visning med konkurrerande monster och yxa. Skilj klart mellan implementerat, endast testmodell och ännu saknat.

**P4 — Sammanhållen hårdvarubudget.** Använd exakta `.sym`/`.lst` från samma build och identifierad ROM. Original `RamEnd=$F8` betyder **120 byte variabler och bara 8 byte stackreserv, inte åtta fria variabelbytes**. Historisk bank2 `CodeEnd=$FF38` ger cirka 72 bytes fram till bankgräns men måste mätas på nytt. Redovisa `TIM64T`/VBlank/overscan, alla 262 scanlines, risk för en enda c76-rad, PF1/PF2 och COLUPF deadlines, stack high water, 16 KB standard F6 och eventuella P1-flimmerfaser. Den teoretiska framtida 16×12/13-kartan är **inte** redan implementerad.

**P5 — Leverans eller blockerare.** Om hela PoC-scope ryms och fungerar: redovisa exakt commit, ändrade filer, ROM .bin/SHA, build, `.lst`/`.sym`, samtliga råloggar, cykel-/bytekostnad, video/skärmbilder från faktisk emulator där det är relevant, samt status per deltest. Om något är omöjligt inom dagens F6/128B, lämna **mätbar BLOCKED/FAIL/INCONCLUSIVE**, ett minimalt reproducerbart motexempel och be om separat MAIN-beslut. Värdera inte modellen eller utvecklarens CI som oberoende PASS.

### 5. ABSOLUTA STOPPVILLKOR

- Ändra aldrig officiell `main`, frysta 3A/3B-baslinjer, tidigare experimentgrenar, canon, PR #9/#11 eller historiska originalbevis.
- **Ingen full integration av rankor/genomhela-stugan-karta** i detta uppdrag. Ingen ny gameplay-svårighet, monsterregler, dörrsystem, ljud/HUD-implementation, Steg 3C, PAL-portning eller fysisk release utan separat beslut.
- Inget F6SC/Superchip, extra RAM, annan cartridge-mapper eller dold maxlängd.
- Ingen merge, force-push, promotion eller självutdelad oberoende VERIFICATION II PASS.
- När ett acceptanskrav inte kan bevisas: STOPPA och återrapportera. Ingen oändlig researchloop, inga påstådda framtida leveranser.

### 6. ÖVERLÄMNING TILL MAIN VIII

Ge en enda sammanhållen rapport med uppmätta resultat och en sammanhållen leverans. Nämn git branch/ref/SHA och byggd ROM/SHA, reproduceringskommandon, testloggarnas faktiska scope och alla kända begränsningar. Projectfilöverföring sker via Google Drive med verifierade direkta URL:er. Om Codex saknar Drive-koppling ska du rapportera detta och lämna filer i GitHub/artefakter för att MAIN kan arkivera på Drive. MAIN VIII samordnar nästa beslut och beställer senare OBEROENDE VERIFICATION II separat.

### 7. SPÅRBARA BESLUT/UNDERLAG

- Auktoriserat GitHub-uppdrag #12: https://github.com/Odourman/The-Cabin-Atari2600/issues/12
- MAIN VIII Beslut 01: https://docs.google.com/document/d/17eKxJyNybLhRoeOAPTgIhMi7zquBJ1J8qw0Kct6cXYU/edit
- MAIN VIII överlämning: https://drive.google.com/file/d/15-cxfdXuCQVIJIYbQvVErvivIoKm6m3P/view
- MAIN VII teknisk lösningsstudie (rådgivande): https://drive.google.com/file/d/1U5atx9HxzckJ_RL9MkSyF9dEYioL4Y2B/view
- MAIN VII senaste CPU-/Stella-rapport: https://docs.google.com/document/d/1idQ8ImBBQfxrrBydWBWqyjlJH5-vj5t9nLRj9kkSZHU/edit
- Total rankkällgenomgång: https://docs.google.com/document/d/1vVNssTDStr4sw4czRMdAkYhVDHKtZbAsY_ACZ5DgT2E/edit

**Nuvarande faktisk status vid utskrift av denna arbetsorder:** Codebase fryst och dokumenterad. Uppdrag godkänt. Codex är INTE startad automatiskt. Ingen ny assembler-ROM, nya testsuccéer eller oberoende godkännande följer av Git-commit som bara lägger till detta dokument.
