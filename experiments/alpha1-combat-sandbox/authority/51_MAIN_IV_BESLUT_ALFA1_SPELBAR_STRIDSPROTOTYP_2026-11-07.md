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
