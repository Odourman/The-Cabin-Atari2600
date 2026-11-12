# THE CABIN — OBEROENDE VERIFIERING, ROLLER OCH HANDOFF

**Status:** Gemensam test- och arbetsmetod. **Inga nya implementationer auktoriseras här.**

## Fyra chattar, fyra olika mandat

- **THE CABIN – MAIN:** spelregler, canon, visuella mål på beslutsnivå, prioritet, uttryckliga scope-beslut och godkännande efter evidens.
- **THE CABIN – ROM DEVELOPMENT:** officiell 6507/TIA-källkod, grafikintegration, byggskript, ROM och utvecklartester inom separat auktoriserat steg; förstudier/PoC endast om uttryckligen beställda.
- **THE CABIN – GRAPHICS:** spriteförslag, färgschema, animationer, PF-kunskap och tekniskt grafiskt underlag; ändrar inte officiell ROM utan uppdrag.
- **THE CABIN – VERIFICATION:** oberoende byggning, Stella-debugging, grafik-/cykel-/funktionstest, avvikelsehantering och begränsad rekommendation PASS/FAIL/BLOCKED; ändrar inte officiell ROM eller spelregler.

**Oberoende betyder** att utvecklarens byggloggar och tester är *tidigare evidens*, inte verifierarens egna körningar. Egna tester ska anges som sådana; återanvänd testharness öppet. Test på riktig hårdvara får endast påstås om det faktiskt utförts.

## Minsta verifieringspaket från ROM DEVELOPMENT

1. Identifierad versionsfil och auktoriserat scope.
2. Full assemblerkällkod inklusive includes, byggskript och dependencies.
3. Exakt `.bin`-ROM och SHA-256; byggkommandon samt DASM-/verktygsversion.
4. Assembly `.lst` och `.sym` och eventuella warnings.
5. Utvecklarens egna reproducerbara emulatorloggar, bilder och relevanta debugger-timing.
6. ROM-/RAM-budget, TIA-resursschema, alla kritiska branchvägar och PF-skrivdeadlines.
7. Kända brister och explicit lista över **INTE implementerat**.

## VERIFICATION:s självständiga prov

- Verifiera hela leveransens filintegritet och ROM-hash. Bygg från originalkällan i separata kopior och jämför binär byte för byte.
- Kör **samma** ROM i Stella (version, mapper, NTSC/PAL, jitter och render-inställningar dokumenteras); egen skärmbild från *körd* ROM.
- Verifiera 262 NTSC-rader eller annan uttryckligen vald standard, synliga rader, VBLANK/VSYNC och konsekvent bildtiming i avsedda prov.
- Mät registerskrivningar mot deadlines; räkna alla branchutfall, sidkorsningar, exakt WSYNC och korrekta initiala tillstånd.
- Kontrollera sprite-/missile-/PF-färgregler, överlappningar, blink/flicker och läsbarhet i worst-case, inte bara mitt på skärmen.
- Granska RAM/stack/pekare, bankbyten och om extra RAM är **autentiskt** när mappern kräver det.
- Stresstesta omstarter, jitter, lång körning och flera initiala tillstånd samt dokumentera reproduktion.
- Testa spelfunktioner **bara när de existerar i versionen**, inklusive dörrar, yxa, fångst/tre knappkanter, monstertouch, MM:SS, A/B.
- Rapportera korrekt scope: `PASS`, `FAIL`, `BLOCKED`, `INCONCLUSIVE`, `NOT IMPLEMENTED`.

## Särskilda framtida worst-case-tester (inte redan godkända)

1. Ljusgrön spets direkt intill kropp, två spetsar samma scanline, även nära vägg och mittlinje.
2. P0 flicka + två P1-monster med överlappande vertikala/horizontella lägen + yxa.
3. P1/M1-färgsambruk i vägg-/fönster- och rumsband; ingen oavsiktlig lila ranka eller grön fiende.
4. Flera långa ranksegment, båda rankor nära varandra/sig själva, rörelsefrihet, hinder, kapning och återväxt, RAM nära gräns.
5. Joystick 8-vägsrörelse med normaliserad diagonal, fire-hold autoattack, tre separata *press edges* vid fångst.
6. Dörrar: en timer per dörr, inaktiv under monsterliv, oberoende dörrar, omedelbar spawn, adderad stängningsbonus, max 2 monster.
7. Monsterkontakt dödlig även under hugg; freeze, kort dödsanimation, blinkande sluttid `MM:SS`, omstart bara GAME RESET.

## Godkännande är alltid versionsbundet

Steg 2-verifieringens `PASS` gäller fem statiska bilder, inte dynamisk ranktillväxt eller spelbarhet. En utvecklarverifierad PoC ersätter inte en oberoende verifiering. Startjitter och c76 ska följas som separat risk till dess de faktiskt hanteras.

## Särskilt om forskning

Om testchatten studerar *Cyloid*, *Snakes*, *AStar*, *2048*, *Pole Position* eller annan tredjepartskod, ska den rapportera:
- Faktiskt kopierad källa och licens eller enbart läst idé.
- Om byggning och emulator verkligen genomförts.
- Om det studerade exemplet har samma TIA-/RAM-/crossover-krav som The Cabin.
- Varför eventuella förkortningar eller undantag från spelregler **inte** införts i officiell kod.

### Framtida formell överlämning

**ROM DEVELOPMENT → VERIFICATION → MAIN** med rapport och filer. GRAPHICS konsulteras om visuell konflikt och kommer med lösningsförslag, men ger inte oberoende slutgodkännande.
