# D-P0-DOOR-POC1 → MAIN IV: BLOCKED, partiell utvecklarleverans

Datum: 2026-11-07. Inte utvecklar-PASS, inte oberoende verifiering och ingen promotion.

## Auktoritet och källor

Beslut 48, handoff och beslut 47 har lästs fullständigt från ac2066682c8e38cee40c701c954869cf93e2fa0a. Alla tre matchar källregistrets byteantal, SHA-256 och Git blob SHA-1. Kopior och register ingår under authority/. Drive-originalen förblir högsta tillämpliga dokumentauktoritet.

Experimentgren: experiment/d-p0-door-poc1. Bas: 85c6bad9bc3545c87a955f89a5cfeb85bda9d96c. Fryst Steg 3B kopierades till experiments/d-p0-door-poc1/. Baslinjer, källmanifest, canon och AGENTS.md är oförändrade; samtliga 27 manifestposter stämmer, se evidence/frozen-integrity.json. Testbildspaketets SHA-256 417b123a4117a6f2e587c0da538133f8033fe7f824fec2daf06f6022c060867b och samtliga interna manifestposter verifierades.

## Implementation

En kandidat-ROM, 4096 byte, SHA-256 3e1175ac5f6a56fd4aebea539095e7b71cd937347917b4482165c14c36ea9a54. Inga alternativa ROM-kandidater har byggts. DASM 2.20.14.1: Complete. (0). Python 3.12.14, Pillow 12.3.0 i separat venv.

Befintlig specialiserad rasterplan används med tre RAM-matade PF-delar i tre dörrband. Fyra orakel används för registertabeller. Absoluta RAM-läsningar tvingas med lda.w så instruktionstiden motsvarar generatorns sjucykels load/store-modell. Detta är en planmodell, inte ett påstående om verifierade deadlines.

Testsekvens: CC, OC, CO, OO, 64 bildperioder per tillstånd, därefter upprepning. DoorTick=$8E är periodräknare modulo 256; DoorState=$8F är tillstånd 0–3. Nio förberedda PF-byte använder $90–$98. Initiering ger CC. Fyra tidigare overscan-väntelinjer ersattes med sekvens-/tabellarbete; joystick och rörelse-/posekod är kopierade från 3B. GAME RESET-vägens sekvensåterställning är ännu inte funktionellt verifierad och ska inte antas.

ROM CodeEnd=$FB74: 1158 byte till $FFFA. GirlIdle/StepA/StepB är kvar på $F800/$F900/$FA00 med nollpadding. RAM-reservation inklusive gamla variabler är $80–$98, 25 byte; 103 byte återstår före stackreserv. Ingen ny explicit stackanvändning eller subrutin infördes. Runtime-regression för rörelse/stack är inte bevisad.

## Körda kontroller och begränsning

Stella 7.0 build 8005, SDL 2.32.4, startade kandidaten som 4K/NTSC i normal huvudloop med SDL dummy/software och ljud av. Körningen tidsbegränsades till 10 sekunder; detta är startup-smoke, inte synlig presentationsverifiering.

Debuggerns autoexec körde frame 3, logTrace, frame 2, logTrace, saveSnap. 9506 faktiska CPU-tracerader och rå PNG ingår. En härledd 160×192-beskärning av CC-centersnapshoten jämfördes med den frysta center_000__D00_CC-bilden: 0 olika RGB-pixlar. Detta bevisar bara den tagna debuggerbildens pixelidentitet. Den är inte en normalt presenterad bild eller bevis för samtliga tillstånd.

## Konkret blockerare och STOPP

Miljöns displaykontroll är inte tillgänglig: inga cua/desktop/open_in_codex-verktyg exponeras, ingen X11-socket finns under /tmp/.X11-unix. Runtime anger remote_desktop enabled=true, state=unknown för ccarenv_b64_Y2NhcmVudl80NmYwMmZkOWVkMDA4MTkxYjg3ZWQ5OTI4MWI4NTNiNg. Stella kan köras med dummy-driver men den körningen upprättar inte kopplingen mellan CPU-/TIA-trace och normalt presenterad SDL-bild. Debuggerstarten loggar dessutom FBSurface::checkBounds()-fel för debuggerfönstrets storlek mot dummy-displayen. Detta är ett verktygs-/visningsproblem, inte bevis för fel i ROM-rastret.

Kravet på faktiskt korrekt normal visning och fullständiga synkroniserade bevis är därför olöst. Ingen PASS lämnas på deadlines, 262 linjer/19912 cykler, fyra lägen, övergångar, väst-/östöverlapp, gångpose/riktningsbyte, rörelseprofil, väggstopp eller F2-reset. Ingen slutsats dras att de misslyckats. O01 och historiska R3-resetavvikelsen förblir öppna. Debuggerbilder ersätter inte normalt presenterade bilder och syntetiska kandidater kallas inte runtime-bevis.

Implementation och vidare kandidatändringar har stoppats. För återupptagning behövs fungerande desktopkontroll eller en verifierbar fångstmetod som binder normal Stella-presentation till CPU/TIA/rambild. Ingen ny funktion behöver auktoriseras; det är den befintliga bevisinsamlingen som är blockerad.

## Leverans och kvarstående arbete

Källor, originalkällkopior, statiska orakel, kandidat-ROM, list/sym, kommandon, bygg-/startloggar, CPU-råtrace och rå-/beskuren bild levereras på experimentgrenen. SHA256SUMS omfattar samtliga leveransfiler före manifestet. Git-commit identifieras i slutrapporten. Ingen merge, release, Steg 3C eller annan implementation är godkänd.

Drive saknas. MAIN IV behöver arkivera GitHub-filerna på Drive och kontrollera byteidentitet innan överlämning. Fullständig oberoende verifiering är inte beställd genom denna leverans.

Originaladresser:
- Beslut 48: https://drive.google.com/file/d/1iSttwU05XqfsVVPC-FUoe6eg8Jpbtq_o/view
- Uppdrag: https://drive.google.com/file/d/1F0b7d3ntg6ownWqdrmlpsRa8MpegnqHl/view
- Beslut 47: https://drive.google.com/file/d/1ZZveM4ReEL-fM37NmHU44QsWKiaR89ga/view
- Statiska P0-orakel: https://drive.google.com/file/d/15MdC0RS0bquFvXOuWIuwi0sIu762WZtF/view
- GRAPHICS-kandidater: https://drive.google.com/file/d/17Fikk2Lrw9nZpXi3sWgSFHjUdjJsLEMK/view
- Ursprunglig 3B-verifiering: https://drive.google.com/file/d/1AWb7TMuG5_H2wgnKxr0pC_Exgg4Q0jGC/view

Inga nya originalkällblockerare har identifierats efter dokumentkopiornas leverans. Blockeraren gäller runtime-bevisningen, inte förnyat utvecklingsmandat.

STOPP → MAIN IV.
