# THE CABIN – MAIN IV → ROM DEVELOPMENT / CODEX | ALFA-1 FULLSTÄNDIGT IMPLEMENTATIONSUPPDRAG

**Status:** Redan auktoriserat genom MAIN IV beslut 51 (2026-11-07). Detta dokument är en **åtkomstkopia och operativ handoff**, ingen ny eller utvidgad auktorisation. Det får läsas helt med vanlig Git-åtkomst: ingen GitHub Issues- eller Google Drive-åtkomst krävs.

## Läs först

1. **Fullständigt, byteidentiskt beslut 51:** https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/51_MAIN_IV_BESLUT_ALFA1_SPELBAR_STRIDSPROTOTYP_2026-11-07.md
   - Original Drive: https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view
   - Original 7 115 byte, SHA-256 `b054b8d958be5c8626d499f34eefaacdce3f2d55f9137789a74dcd5c072479fb`, Git blob SHA-1 `78ce6701b143d85747b417af66f894957da345b2`.
2. **Fullständiga, byteidentiska originalkällor 00–03:** 
   - https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/00_LAS_MIG_FORST_OCH_AUKTORITET.md
   - https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/01_CANON_MASTER_SPEC_v1_1_ORIGINAL.md
   - https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/02_BESLUTSAUDIT_FRAGA_01_50_ORIGINAL.md
   - https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/03_OPPNA_FRAGOR_OCH_TESTGRANSER_ORIGINAL.md
3. **Fryst utgångsbaslinje:** `main` commit `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`, katalog `baselines/step3b/`, ROM SHA-256 `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502`.
4. **Separata spår:** D-P0-DOOR-POC1 commit `df60841e92371d31f957f7e7c03924187c339917` är separat och ska inte införas i ALFA-1. Dess senare oberoende FAIL och MAIN IV beslut 52 om reset är **inte** en grind för denna spelbara sandbox. Behåll alla frysta baslinjer och PR #9 orörda.

## Kör uppdraget utan ytterligare mikrobeslut

- Skapa först **egen isolerad feature-gren** `feature/alpha1-combat-sandbox-20261107` baserad på angiven fryst main, och arbeta enbart under `experiments/alpha1-combat-sandbox/`. **Arbeta inte i denna källkopiegren.**
- Inom beslut 51 får du göra interna iterationer självständigt. Prioritera spelbar ROM i Stella: flickans rörelse/gång, ett jagande monster, riktade yxhugg, kroppskontakt/död, återställning med GAME RESET. Följ ALLA detaljer i den fullständiga beslutstexten nedan.
- Håll kanon och testsandbox skilda. Den enda testmonstervarianten tål ett yxhugg och teststartens monsterposition är **inte** den slutliga spelstarten. Ändra inte någon annan spelregel.
- Bygg för riktig Atari 2600 NTSC med DASM, 4K som första alternativ. Endast om faktiskt nödvändigt i detta experiment är **standard F8 8K** tillåten, **inte** extra RAM/F8SC. Dokumentera eventuell bankväxling. Respektera TIA/CPU-budgeten.
- Leverera `.bin`, all ändrad källa, reproducerbart byggskript, `.lst`, `.sym`, SHA-256, kort README med kontroller och NOT IMPLEMENTED, samt utvecklartest i Stella eller exakt blockerare. GitHub feature-gren; högst en draft PR. **Ingen merge, ingen release, ingen Steg 3C, inga oberoende PASS-anspråk.**
- Om en källa är otillgänglig: jämför exakt med original-/Git-kopiorna; STOPP bara om en **faktiskt obligatorisk** auktoritativ källa saknas eller hårdvaran ger ett konkret hinder. Återrapportera till MAIN IV när du har **BUILD/PLAYABLE**, PARTIAL eller BLOCKED.

## Ursprunglig fullständig Issue #10-överlämning

Texten nedan är hela originaluppdraget som tidigare publicerades i GitHub Issue #10. Den är inkluderad eftersom GitHub Issues returnerar `Forbidden` i Codex-sessionen. Innehållet ger ingen ny rätt att gå utanför beslut 51.

---

# CODEx / ROM DEVELOPMENT activation – ALFA-1

**The complete source of authority is the unchanged Drive original:** https://drive.google.com/file/d/145oBr-nuj-72FGzp15uzak-9yVAzbfmk/view
**SHA-256 of exact Markdown decision:** `b054b8d958be5c8626d499f34eefaacdce3f2d55f9137789a74dcd5c072479fb` (7,115 bytes).

**IMPORTANT:** Codex may be unable to access Drive. The exact full, original Markdown decision is reproduced below. The original source texts are also mirrored byte-identically in a docs-only branch. The originals on Drive retain authority. The issue creation alone does NOT launch Codex work; it is a deliverable to be given to the dedicated ROM DEVELOPMENT/Codex session.

## All four original source documents (read before implementation)
- [00_LAS_MIG_FORST_OCH_AUKTORITET.md](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/00_LAS_MIG_FORST_OCH_AUKTORITET.md)
- [01_CANON_MASTER_SPEC_v1_1_ORIGINAL.md](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/01_CANON_MASTER_SPEC_v1_1_ORIGINAL.md)
- [02_BESLUTSAUDIT_FRAGA_01_50_ORIGINAL.md](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/02_BESLUTSAUDIT_FRAGA_01_50_ORIGINAL.md)
- [03_OPPNA_FRAGOR_OCH_TESTGRANSER_ORIGINAL.md](https://github.com/Odourman/The-Cabin-Atari2600/blob/docs/mainiv-alpha1-canon-source-copies-20261107/docs/source-copies/mainiv-alpha1-20261107/03_OPPNA_FRAGOR_OCH_TESTGRANSER_ORIGINAL.md)

## COMPLETE MAIN IV DECISION 51, not paraphrased

---
# THE CABIN – MAIN IV | Beslut 51: ALFA-1, spelbar stridsprototyp

Datum: 2026-11-07. Klass: **separat, uttrycklig auktorisation för en isolerad utvecklingsprototyp** efter användarens godkännande att prioritera faktisk spelbar utveckling. Detta är INTE en ändring av spelcanon, ett officiellt Steg 3C, en promotion eller en åtgärd för att neutralisera Steg 3B/R3/O01.

## Varför detta steg

Projektet har gått in i en för tung upprepning av små verifierings- och arkivsteg. Beslut 50 om oberoende D-P0-DOOR-POC1-verifiering gäller fortfarande, men dess resultat skall **inte** vara en allmän grind som hindrar separat, isolerad prototyputveckling. Nästa primära framsteg skall vara en verklig körbar Atari 2600-ROM där spelaren kan styra flickan, möta ett monster, slå med yxan och förlora. Den skall gå att provspela i Stella, inte bara bestå av statiska bilder eller kodanalys.

## Auktoriserad utveckling: ALFA-1 COMBAT SANDBOX

ROM DEVELOPMENT/Codex får inom **ett sammanhängande uppdrag** skapa en isolerad prototyp från den frysta 3B-källbaslinjen på GitHub `main` vid `85c6bad9bc3545c87a955f89a5cfeb85bda9d96c`:

- Skapa separat gren, förslagsvis `feature/alpha1-combat-sandbox-20261107`, och isolera all ny kod i `experiments/alpha1-combat-sandbox/`. Ändra inte `baselines/step3a`, `baselines/step3b`, deras referens-ROM, manifest, AGENTS.md, spelcanon, huvudgren eller PoC1-gren. Ingen merge eller promotion.
- Behåll den existerande stugan och flickans P0-rörelse, åtta riktningar, väggränser, två kroppsvändningar och sex gångposer. Ändra dem bara i den isolerade prototypkopian om en verklig integration kräver det, och dokumentera eventuella regressionsrisker.
- Visa **ett** monster som självständigt rör sig i fyra huvudriktningar och jagar flickan med viss riktningsfördröjning, långsammare än henne. Läsbar figur räcker för ALFA-1. Välj en tillåten **en-träffsvariant** som testmonster; det är ett valt fall inom canonintervallet 1–5 träffar, inte en ny fast regel.
- Gör en **spelarstyrd yxattack** åt upp/ner/vänster/höger med joystickens riktning (diagonaler prioriterar horisontellt, neutral använder senaste riktning). Första eldtrycket ska ge omedelbart hugg och hållen knapp upprepa hugg; spelarrörelsen får fortsätta under attack. En synlig provisorisk yxrepresentation och matchande träffområde får testas i denna sandbox, men är **inte** godkänd slutgrafik. Inga gratis träffar utanför redovisat träffområde.
- Verifierbara utfall i ROM: giltig yxträff tar bort en-träffsmonstret; kroppskontakt med levande monster dödar flickan även under attack; efter död fryses spelförloppet; **GAME RESET** återställer testomgången. Testets eventuellt förenklade dödsutseende är uttryckligen inte slutlig dödsanimation eller MM:SS-lösning.
- Endast i **ALFA-1:s tydligt märkt tekniska testsituation** får monstret placeras direkt vid ett dokumenterat startläge nära en sida för att snabbt kunna provspela strid. Detta är **inte** den kanoniska spelstarten, ingen ändrad dörrregel och ingen implicit spawnfunktion i slutspelet. Implementera **inte** ännu den slutliga slumpmässiga dörr-/monsterlogiken; den får inte ersättas med det här testläget vid senare integrering.

**Målet är ett spelbart möte, inte ett färdigt spel.** Två självständiga dörrtimers, dörrstängning, andra monstret, ranktillväxt/kapning/fångst, överlevnads-HUD `MM:SS`, fullständig dödsanimation, A/B-svårighet och ljudeffekter är **NOT IMPLEMENTED i ALFA-1** om de inte redan följer oförändrat av baslinjen. Ingen avsaknad får framställas som ny spelregel. Koppla inte in oberoende ännu ofärdiga D-P0-DOOR-POC1-ändringar som obligatoriskt beroende.

## Teknisk frihet, gränser och arbete utan fler mikrobeslut

- Bygg först för äkta 2600 NTSC med DASM och Stella. Använd befintlig 4K-kärna om möjligt. Om ROM-utrymme faktiskt hindrar prototypen är **standard 8K F8-bankväxling tillåten endast på denna isolerade experimentgren** med dokumenterad banksäkerhet; det beslutar inte om officiell kassettstorlek, extra RAM, PAL eller ändrade spelregler. **Superchip/F8SC och annan extra RAM kräver senare uttryckligt beslut.**
- Teknik för monster/sprite/yxa får utformas inom TIA:s verkliga begränsningar; temporärt grafiskt testutseende skall vara tydligt märkt. Ingen modern framebuffer, artificiell AI eller godtyckliga regelkompromisser. Inga överträdelser av 76 CPU-cykler per skärmrad får döljas.
- ROM DEVELOPMENT får arbeta igenom interna koditerationssteg självständigt och göra egna tester utan att fråga MAIN inför varje kodändring. Prioritera **en körbar, provspelbar ROM** före långa preflight-rapporter. Om ett konkret hårdvaruhinder stoppar även en avgränsad sandbox, rapportera det med kod/ROM och minimal evidens, inte flera nya separat beställda förstudier.
- Endast detta prototypscope auktoriseras; inga extra spelregler, ingen godkännandeöverföring från PoC1, ingen merge till `main`, inget officiellt Steg 3C. MAIN prövar senare om prototypen är redo för verifiering eller fortsatt implementation.

## Leverera ett synligt utvecklingsresultat

1. Körbar ALFA-1 `.bin`, källa, byggskript, list/sym och SHA-256 i en **ny** isolerad GitHub-gren; bevara exakt utvecklarcommit.
2. Stella-körning med minst ett verkligt normalt spelpresenterat bild-/skärmprov (om miljön fungerar); ange emulatorversion. Kort skärminspelning eller sekvens med tydligt stridsutfall om möjlig, annars en konkret blockerare.
3. Kort README: kontroller, reproducerbart byggkommando, vad som faktiskt fungerar, testvärden, buggar och explicit `NOT IMPLEMENTED` enligt ovan.
4. Rapportera till MAIN IV **BUILD/PLAYABLE**, **PARTIAL** eller **BLOCKED**, utan oberoende PASS-anspråk. Publicera GitHub-adresser och SHA-256; om Drive saknas använd den redan beprövade GitHub-leveransvägen. Ingen merge, högst en draft PR.

Inget nytt separat designgodkännande krävs för varje intern koditeration inom ovanstående avgränsning. Nästa huvudleverans ska vara en **spelbar ROM**.

## Källauktoritet och spårbarhet

- Fryst 3B-källbaslinje: https://github.com/Odourman/The-Cabin-Atari2600/tree/85c6bad9bc3545c87a955f89a5cfeb85bda9d96c/baselines/step3b
- Kanonisk masterspec v1.1 (original på Drive): https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view
- Spelregelbesluten fråga 1–50: https://drive.google.com/file/d/16_plohQ03Vaouj-5VTSN1YQH_--d4scb/view
- Öppna detaljfrågor: https://drive.google.com/file/d/1eHxXG40P94E433Aijd4ly1KIWKh4gq_N/view
- Tidigare PoC1 beslut 48: https://drive.google.com/file/d/1iSttwU05XqfsVVPC-FUoe6eg8Jpbtq_o/view
- Pågående oberoende PoC1-testorder beslut 50: https://drive.google.com/file/d/1Y81GKeSjtnTn1kZa0Ph-T01gZlLLrGtC/view
- GitHub-kopior av 00–03 från Drive, byteidentitet verifierad separat, **inte ersättande auktoritet**: `docs/mainiv-alpha1-canon-source-copies-20261107`.

**STOPP → MAIN IV först vid kodleverans eller ett verkligt tekniskt blockerande designbeslut.**


---

**Routing:** STOP → MAIN IV with playable developer deliverable. No merge, no independent PASS, no source/canon baseline edits.
