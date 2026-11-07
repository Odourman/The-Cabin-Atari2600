# THE CABIN – MAIN IV → ROM DEVELOPMENT / CODEX
## ALFA-1 COMBAT SANDBOX – fullständigt implementationsuppdrag

Datum: 2026-11-07. Klass: utvecklingshandoff under befintligt **MAIN IV beslut 51**. **Ingen ny auktorisation, ingen ändring av scope eller canon.** Dokumentet är skrivet för Codex med fungerande Git-åtkomst men blockerad åtkomst till GitHub Issues och Google Drive.

## 1. AUKTORITET OCH OBLIGATORISK LÄSNING

**Läs hela originalbeslut 51 innan kodning.** Byteidentisk fullständig GitHub-kopia på samma gren:

`docs/source-copies/mainiv-alpha1-20261107/51_MAIN_IV_BESLUT_ALFA1_SPELBAR_STRIDSPROTOTYP_2026-11-07.md`

Original på Drive: https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view

Identitet för beslut 51: **7 115 byte**, SHA-256 `b054b8d958be5c8626d499f34eefaacdce3f2d55f9137789a74dcd5c072479fb`, Git blob SHA-1 `78ce6701b143d85747b417af66f894957da345b2`.

Läs även de fyra fullständiga, byteidentiska projektdokumenten från samma GitHub-gren innan implementation:

- `docs/source-copies/mainiv-alpha1-20261107/00_LAS_MIG_FORST_OCH_AUKTORITET.md`
- `docs/source-copies/mainiv-alpha1-20261107/01_CANON_MASTER_SPEC_v1_1_ORIGINAL.md`
- `docs/source-copies/mainiv-alpha1-20261107/02_BESLUTSAUDIT_FRAGA_01_50_ORIGINAL.md`
- `docs/source-copies/mainiv-alpha1-20261107/03_OPPNA_FRAGOR_OCH_TESTGRANSER_ORIGINAL.md`

**Gren med enbart källkopior:** `docs/mainiv-alpha1-canon-source-copies-20261107`. GitHub-originalkopiorna är en åtkomstlösning; auktoriteten ligger kvar i Drive-originalen och projektets fastställda auktoritetsordning. Läs `00_...` för prioritet vid motsägelser. Issue #10 är **inte** ett obligatoriskt lässteg och ska inte åter orsaka STOPP om det svarar `Forbidden`.

Fryst teknisk utgångspunkt: repository `Odourman/The-Cabin-Atari2600`, `main` exakt commit `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`, katalog `baselines/step3b/`. Referens-ROM Steg 3B SHA-256 `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502`. Historiska Steg 3B saknar fortfarande övergripande oberoende PASS; R3 och O01 är öppna. Bygg inte vidare på dörr-PoC1 och tillgodoräkna dig inte den som verifierad.

## 2. ETT SAMMANHÄNGANDE UTVECKLINGSMANDAT

Skapa en **egen ny experimentgren**, förslagsvis `feature/alpha1-combat-sandbox-20261107`, med `main`-commit ovan som förälder. Lägg samtliga nya prototypfiler under `experiments/alpha1-combat-sandbox/`. Kopiera in den frysta Steg 3B-källan som prototypbas; skriv aldrig till originalkatalogen. Ingen merge, promotion eller officiellt Steg 3C.

**Leverera en riktig provspelbar Atari 2600 NTSC-ROM med följande funktioner samtidigt:**

1. **Flickan/stugan:** bevara stugan, P0-flickans vänster-/högervändningar, åtta joystickriktningar, 8.8-rörelseprofil, väggränser och samtliga sex gångposer (idle, StepA, StepB åt vardera håll). Om integration kräver intern ändring i prototypkopian, redovisa exakt vilken och varför.
2. **Ett monster:** synlig provisorisk figur som självständigt jagar flickan i fyra huvudriktningar, med viss riktningsfördröjning och lägre rörelsehastighet än flickan. Välj det av canon tillåtna testfallet där monstret tål **en yxträff**, inte en slutlig regel för spelet. Monsterstart nära en stugsida får endast vara ett tydligt märkt, reproducerbart **ALFA-1-testläge**, inte normal spelskapelse/spawn.
3. **Yxattack från spelaren:** joystickriktning upp/ner/vänster/höger; vid diagonaler prioriteras horisontell attackriktning; vid neutral joystick används senaste riktning. Första tryck på fire ger omedelbart hugg; hålls knappen nedtryckt upprepas hugg. Flickan får fortsätta gå under attack. Visa ett enkelt temporärt yxtecken och definiera dess verkliga träffområde; ett monster utanför området får inte träffas. Testgrafiken är **inte** godkänd slutgrafik.
4. **Verkligt spelutfall:** korrekt yxträff besegrar och tar bort monstret; kroppskontakt med ett levande monster dödar flickan, även om en attack pågår; efter död fryser testomgångens spelhändelser. **Normal GAME RESET/F2** ska återställa spelarposition, monster, attack- och dödstillstånd så att ett nytt möte kan spelas.

**Hela detta uppdrag är redan auktoriserat i beslut 51.** Utför nödvändiga interna kodändringar och egna iterationer självständigt; begär inte ytterligare mikrobeslut för varje delmoment. Prioritera en körbar upplevelse med korrekt markerade begränsningar. Om en faktisk Atari 2600/TIA-/ROM-gräns stoppar arbetet, redovisa exakt den och bästa lilla återstående leverans. Inga godtyckliga nya designregler.

## 3. TEKNISKA GRÄNSER

- Körbart på verklig Atari 2600-arkitektur med **DASM och Stella**. Sikta först på befintlig **4K NTSC**.
- Endast om ROM-utrymme faktiskt tar slut: **standard 8K F8-bankväxling** får införas **inom denna isolerade gren** och ska dokumenteras och bygg-/banktestas. Detta väljer inte framtida officiell kassettstorlek. **Inte F8SC/Superchip, extra RAM eller andra mappers.**
- Respektera TIA, kernel, VBLANK/overscan och **76 CPU-cykler per scanline**. Ingen modern framebuffer, spelkörnings-AI, ny kanon, dold spritesänkning eller omärkliga timingkompromisser. Tillfällig sprite- och yxgrafik är tillåten endast som testutseende.
- Ändra inte: `baselines/step3a`, `baselines/step3b`, deras bygg-/referens- och manifestfiler, repository `AGENTS.md`, den officiella canon, `main`, eller `experiment/d-p0-door-poc1`. Undvik andra funktions- och arkivgrenar.

**Utanför ALFA-1:** två oberoende riktiga dörrtimers och stängning, andra monstret, slutlig slumplogik för dörr-/monsterstart, vinranketillväxt/kapning/fångst, överlevnads-HUD `MM:SS`, slutlig dödsanimation, A/B-svårighetsval, ljudeffekter, komplett yxanimation och PAL. Märk dessa som `NOT IMPLEMENTED`; ändra aldrig canon för att få prototypen att se klar ut.

## 4. ENKLA GENOMFÖRANDE- OCH LEVERANSKRAV

Det är fritt att internt dela kodningen i sammanhängande iterationer, men inget nytt godkännande från MAIN behövs per iteration. Bevisa som utvecklare minst att spelaren faktiskt kan styra flickan, att monstret syns och jagar, att fire slår i avsedd riktning, att minst ett spelutfall (monster dödat respektive flicka död) fungerar, och att F2 startar ett nytt försök. En ROM som bara kompilerar utan fungerande kärninteraktion är `PARTIAL`, inte `BUILD/PLAYABLE`.

Leverera på den **egna** experimentgrenen:

- `*.bin` (4K eller påvisat nödvändig 8K F8), komplett assemblerkällkod, hjälpfiler, reproducerbart byggskript, `.lst`, `.sym`, filstorlek och SHA-256.
- En kort README med riktiga joystick/fire/F2-kontroller, teststartläge, vad som fungerar, kända buggar, vad som är provisorisk grafik och tydligt `NOT IMPLEMENTED` för framtida funktioner.
- Minst ett faktiskt Stella-test i normalt spelpresentationsläge (om det går), gärna kort bildsekvens eller inspelning av stridsutfall. Redovisa version, testmetod och eventuella miljöblockerare; fejka inte visuella bevis.
- Git-commit, branch, exakta filvägar och en kort återrapport `BUILD/PLAYABLE`, `PARTIAL` eller `BLOCKED`, **inte** ett oberoende verifierings-PASS. Om extern Drive-åtkomst hindras, lägg komplett utvecklarleverans på GitHub-grenen för byteverifierat efterföljande intag av MAIN IV.
- Högst en **draft PR**, och ingen merge eller release. Om PR-skapande svarar `Forbidden`, behåll pushad experimentgren och rapportera länken; det hindrar inte det faktiska kodarbetet.

## 5. GRIND OCH STOPP

**Ingen fullständig extra PoC1-verifiering, kodrättning av PoC1, R3-/O01-åtgärd, ny canonical design eller Steg 3C ingår i detta ALFA-1-uppdrag.** De hanteras i separata arbetsspår. Den gamla GitHub-Issue-åtkomstspärren är inte längre skäl att avstå implementation om alla nämnda Git-filer kan läsas och verifieras. Om en specifik **annan obligatorisk originalkälla** faktiskt saknas: identifiera exakt vilken och varför den är nödvändig; annars fortsätt utvecklingen.

**STOPP → MAIN IV först när du har en körbar ALFA-1-utvecklarleverans eller ett konkret tekniskt hinder.**
