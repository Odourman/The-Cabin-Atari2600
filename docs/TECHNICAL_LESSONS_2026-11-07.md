# THE CABIN – MAIN IV | LÄRDOMAR, TEKNISKA VAL OCH NÄSTA BÄSTA STEG

**Datum:** 2026-11-07. **Status:** rådgivande, dokumenterad syntes från 14-filars researchleverans, faktisk fryst assembler, verifieringsoriginal samt MAIN-beslut 51–52. Detta är ingen ny auktorisation, ROM-verifiering, canvas-/grafikändring eller utökad canon. Teknikförslag markeras som **förslag** och får prövas endast inom rätt befintligt scope.

## De viktigaste lärdomarna

### 1. Resultat ska vara spelbara, inte administrativt perfekta

Det har blivit för många beslut, arkivförflyttningar och fullständiga testomtag per liten del. Den bästa nästa mätpunkten är **en faktiskt körbar och spelbar stridssituation** enligt beslut 51. Codex får själv iterera och göra snabba utvecklartester L0–L2 i detta uppdrag. En enda sammanhållen leverans går till MAIN för beslut om senare oberoende kontroll. Research/Graphics kan ge råd, men varken en idé eller ett statiskt bild-PASS får behandlas som en grind för orelaterat kodarbete.

### 2. Återanvänd ett fungerande fundament och mät faktiska konfliktpunkter

Steg 3B har fryst P0-flicka, 8.8-rörelse, sex poser, väggar och fungerande grundläggande PF. **För ALFA-1:** kopiera denna källbas till egen experimentkatalog och **försök lägga till P1-monster och synlig M0-yxa med minsta nödvändiga kerneländring**. Extern källkod [Cyloid](https://github.com/keithadler/cyloid/blob/main/game.asm) är en användbar P0/P1/M0/PF-analogi men **inte** testad The Cabin-implementation; dess uppgivna cykeltal är författarens, inte projektets mätning. Förbered spritevärden i VBLANK/overscan och kontrollera samtliga verkliga PF-/sprite-deadlines; 76 cykler/rad betyder inte 76 fritt flyttbara cykler.

### 3. Separen hårdvarubild från spelvärld och kollision

P0=flicka, P1=**ett** ALFA-testmonster, M0=provisorisk fyrvägsyxa, PF=stuga. Beräkna logiska positions- och riktningsbaserade AABB/swept-träffar i spelmodellen, oberoende av TIA:s kollision-latch, ritflimmer eller en temporär grafisk förenkling. Yxans **synliga** form ska inte lova större räckvidd än den faktiska logiska träffytan. Vid monsterkontakt ska flickan dö även under sving; samtidigt attack-/kontaktgränsfall C09 är ännu inte en ny permanent spelregel. ALFA får dokumenterad sandboxordning inom redan godkänt scope.

### 4. TIA-register är delade – kontrollera bieffekter

`COLUP0` styr P0 **och M0**, så yxan kan inte automatiskt få egen färg. **`NUSIZ0` D0–D2 styr P0-kopior/storlek, D4–D5 M0-bredd**: en helbytesbreddskrivning utan bevarade P0-bitar kan duplicera/förstora flickan. Kontrollera också `RESMP0` så yxan inte låses till spelaren på fel sätt. `COLUP1` delas av P1/M1, `COLUPF` av PF/ball. Detta är hårdvarurisker och **inget uppmätt fel i en ALFA-ROM**. Minimera icke-nödvändiga registerskrivningar i kritiska rasterrader.

### 5. F2-reset kräver logik **och** renderat state i samma period

PoC1:s oberoende FAIL är informativt: F2 gav centrerad P0 men `DoorState=CO` och gammal `DoorTick` eftersom resetvägen inte återställde de nio PF-renderbytes som initierats vid kallstart. Beslut 52 tillåter en riktad atomär korrigering med test av samma **normalt presenterade** F2-period, sedan kort selektiv regression. Återanvänd **inte** PoC1:s felaktiga resetkedja i ALFA; skapa istället en enda tydlig SWCHB/F2-initialisering för spelare, monster, attack, dead-state och displaystatus. Kalla aldrig utvecklarprov för oberoende PASS.

### 6. ROM-bankning löser inte RAM eller TIA-bandbredd

Standard 8K **F8** kan användas enbart i ALFA-sandbox **om verklig 4K-ROM-plats tar slut** och banksäkerhet dokumenteras; det tillför **0 byte RAM och 0 TIA-objekt**. F8SC/Superchip kan ge 128 byte extra RAM men är **inte** beslutat. Framtida vinranksvägar är stora RAM-risker. Exempel i research med hypotetisk 111-byte fast overhead ger över 128 byte redan för två medellånga rankor (packad väg 135 B totalt), men det är **inte** en uppmätt budget i spelet och får inte bli en omotiverad cartridge-gate.

### 7. Slutspelskerneln kan behöva zoner, men det är en hypotes

Två monster på samma rasterhöjd, två långa kapbara rankor, bruna väggar/grön kropp/ljusgrön spets och MM:SS kan kollidera i TIA:s register-, färg- och RAM-resurser. Research föreslår **hybrid med separata band/HUD, kompakt rankväg via RLE eller tvåbitssteg och små ritcachar**. Ingen generaliserad kernel har testats som klarar samtliga nåbara lägen. 4/30 lyckade färgfall i ett tidigare försök fäller **den kandidaten**, inte hela spelet. Undvik visuella regelkompromisser utan senare MAIN-beslut och kvantifierat motbevis.

### 8. Kvalitet på bevis är viktigare än antal bilder

Det krävs same-period-koppling mellan CPU/TIA-spår och **normalt presenterad SDL-bild** för att styrka pixelsanning. PoC1 exkluderade 93 osäkert korrelerade presentationer korrekt; de är inte ROM-fel. Att 1 242 bilder överensstämmer innebär inte att GAME RESET är PASS. För nya funktioner: byggidentitet/SHA, kort riktig Stella-provspelning och målmedvetna regressioner (L0–L2) under kodning; **L3 oberoende VERIFICATION** först efter sammanhållen kandidat. Bevara R3/O01 som öppna historiska risker, inte automatiska blockeringar för ALFA.

### 9. Färre och tydligare källingångar, inga behörighetsfällor

En Codex-session fick `Forbidden` på GitHub Issue #10 trots Git-åtkomst. Därför ska ett uppdrag som måste kunna läsas av utvecklaren finnas som **vanlig text på en Git-gren**, i första hand det kompletta `HANDOFF_MAIN_IV_TILL_CODEX_ALFA1_FULLSTANDIGT_UPPDRAG_2026-11-07.md` och originalkopian av beslut 51. README/AGENTS är navigering och operativa instruktioner, **inte** nya mandat. Drive-original behåller beslutsauktoritet. `04_AKTUELL_STATUS...` från 4 november och den gamla README:s ”read-only preflight” är **historiska statusar**, inte gällande för beslut 51.

### 10. Extern kod är lärmaterial, inte färdig lösning

Research öppnade bl.a. Cyloid, 2600-Snakes, AStar och Stella-källor. En GitHub-länk, MIT-notis eller en kommenterad cykeltabell bevisar varken att en tredjeparts-ROM byggts eller att licensen medger all tänkt återanvändning. AStar är GPLv3, historiska kommersiella källor har oklar/inskränkt vidareanvändning. **Undvik tyst kodkopiering**; granska licenshuvud, fil/commit och attribution före eventuell import. Nya tekniska idéer och fritt beskrivna mönster kan användas som rådgivning utan att ändra canon.

## Vad Codex bör göra nu – inget nytt mandat

1. Läs hela beslut 51 och fullständiga Git-handoff från docs-grenen; kontrollera original-SHA och exakt `85c6bad...`.
2. Implementera i **separat ALFA-featuregren** från fryst Steg 3B, under `experiments/alpha1-combat-sandbox/`. Inga ändringar av `baselines/`, PoC1, canon eller huvudgren.
3. Prioritera i en och samma kodomgång: rörlig P1-jakt, riktat och synligt M0/P0-yxhugg, riktig träff/miss, död vid monsterkontakt, fryst död och normal F2-omstart. Återanvänd 3B-bild/rörelse; dokumentera provisoriska numeriska testvärden och `NOT IMPLEMENTED` för resten.
4. Mät korta kritiska TIA-rader med faktiska assembler-/Stella-spår; kontrollera `NUSIZ0`/`RESMP0`, P0-regression och SWCHB reset. F8 endast vid **bevisad** ROM-brist; F8SC inte tillåten.
5. Leverera **en verkligt spelbar ROM** med gren/commit, binär-/källhashar, reproducerbar `build.sh`, `.lst/.sym`, ett synligt Stella-prov och faktiska interaktionsutfall träff, död och omstart. Annars `PARTIAL`/`BLOCKED` med exakt reproducerbar felorsak. Ingen promotion eller självutdelad independent PASS.

**PoC1 enligt beslut 52 är ett lägre prioriterat, separat reparationsspår**, inte en blockerande förutsättning för ALFA. Öppna C01–C16 ska förbli testvärden/frågor där de inte redan avgjorts; introducera ingen ny spelregel i tysthet.

## Direktlänkar

- [MAIN IV beslut 51, ALFA-1](https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view)
- [MAIN IV beslut 52, PoC1-reset](https://drive.google.com/file/d/15mMKYRXyCw2X_7URxxfTtecTnZF4GNqH/view)
- [Fryst Steg 3B-kod](https://github.com/Odourman/The-Cabin-Atari2600/tree/85c6bad9bc3545c87a955f89a5cfeb85bda9d96c/baselines/step3b)
- [Researchpaket på Drive](https://drive.google.com/drive/folders/1Updy9So7vCYsuDl9cFybJFSR_2HwqiYa)
- [Research: beslutsöversikt](https://drive.google.com/file/d/1Ii_DyiA5A1FTAGFS0GW0iGOBeU07-b1m/view)
- [Research: huvudrapport](https://drive.google.com/file/d/1rdvIdyILYyIEXTmFAcbceE3j-BAZ7gvG/view)
- [Research: källkod/licenser](https://drive.google.com/file/d/1nSBpPKWPCU87Tr5PubrnTLwOHhZaVcsx/view)
- [Research: testmatris, ej auktoriserad](https://drive.google.com/file/d/1eIiPZKyVeTim9zPe52pYoTwmyGz8xRO5/view)

**STOPP: lärdomarna ändrar varken spelcanon, tillåtet implementationsscope eller verifieringsgrindar.**
