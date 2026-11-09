# 05_VERIFICATION_II_TESTPLAN_UTKAST_F6_VINRANKOR_MAIN_VII_2026-11-09

THE CABIN — MAIN VII | VERIFICATION II — OBEROENDE TESTPLAN, UTKAST F6-VINE-INTEGRATION-01
Datum: 2026-11-09
STATUS: FÖRBEREDD, EJ BESTÄLLD. Ingen ROM-leverans finns ännu för denna framtida integration. Detta dokument är ingen automatisk verifieringsauktorisation, ingen förändring i B53 och inget befintligt PASS.
1. STARTVILLKOR
VERIFICATION II får börja först efter separat MAIN-/användarbeslut med angiven EXAKT commit, utvecklargren, ROM-filnamn, byte-storlek, full SHA-256, källor/buildverktyg/.lst/.sym och ett arkiv som faktiskt är åtkomligt. Den historiska B53-testordern gäller äldre ALFA-1/F8 @ f7994201c3ec661e1e1a1efaf3aec87ac5f82f70 och 8192-byte ROM; dess scope kan INTE återanvändas för senare F6. F6 har inte generellt oberoende PASS.
2. METOD OCH OBEROENDE
Utvecklarens GitHub Actions, interna tester, gamla Stella-skärmbilder och 16x12 4K-PoC är referenser, inte verifierarens egna resultat. Bygg original från fryst Git-commit i separat arbetskopia med egen DASM, beräkna SHA-256 från ROM-bytes och jämför levererad binär byte för byte. Kontrollera att inget i main/baselines/PR #9/#11 ändrats genom denna kandidat.
Kör verklig Stella (exakt version, mapper F6, NTSC, SDL/TIA/debuggerinställningar redovisas) och dokumentera egen inputmetod. Ingen tyst RAM-patchning. Om automatiserad X11-joystick inte påverkar verklig RIOT-ingång: diagnostisera test-harness och rapportera BLOCKED/INCONCLUSIVE för det fallet i stället för att tillskriva ROM en rörelsebugg.
ROM, källcommit och varje skärm-/state-/CPU-prov måste ha samma identitet. Genomför egna testmetoder och råloggar; om utvecklarens kod återanvänds, deklarera det separat. Ingen kopiering av utvecklar-PASS till oberoende PASS.
3. TESTMATRIS (OBEROENDE UTFALL PER RAD)
A. IDENTITET: Exakt pinad commit, 16384-byte standard F6, fyra byggbara banker, all binär integritet och korrekt mapper, inga extra RAM-bytes/Superchip, SHA-256 och reproducerbar build.
B. RAM/ROM/STACK: Mät verkliga variabelintervall, stack high-water, bank CodeEnd med matchad .sym/.lst, alla bankväxlingsstubs och värsta temporära arbetsstack; inga övertramp.
C. NTSC TIMING: 262 linjer efter startup för riktade samt långa naturliga fall; VSYNC/VBLANK/overscan, PF0/PF1/PF2/COLUPF- och P0/P1/M1-skrivdeadlines, sidkorsningar och mest belastade kodgrenar. Ett medelvärde över frames ger inte PASS.
D. GEMENSAM KARTA: Se två oberoende rankor som kan gå genom den gamla y=86–105-luckan och står kvar i ett fysiskt sammanhängande cellrum, med korrekta rötter i två svarta fönster. Alla visuella, kollisions- och träffkoordinater motsvarar samma innehåll. Ingen vägg, dörr, HUD eller färg korrumperas.
E. VÄGINVARIANTER: Med deterministiska seed/riktade scenarier: ingen förgrening, dubbelt ägande, sidokontakt mellan rankor eller självloop. Verifiera både befintliga celler och framtida tillväxt, 90-graderssväng och hinderförsök.
F. KAPNING: Giltig verklig yxattack kan träffa ÖVRE och NEDRE ranka oavsett kartregion; rot-nära/mitt/spets-nära, efter sväng, efter tidigare kapning och efter återväxt. Endast fel riktning eller verkligt utanför träffområde ger miss. Kvarvarande rot bevaras och rätt svans tas bort.
G. COLLISION: Grön kropp blockerar flicka och monster, men fångar inte. Endast ljusgrön spets fångar; hon stoppas direkt. Annan ranka fortsätter växa. Tre särskilda nya fire-kanter ger frigörelse och hållen knapp ger inte flera kanter. Monster prioriteras framför ranka vid samma yxhugg.
H. DÖRRAR/MONSTER: Fyra öppet/stängt-kombinationer och korrekt visuell form, oberoende dörrar, monsterankomster enligt senast uttryckligen beslutade starttider, jakt, tålighet 1–5, stun/knockback, beröringsdöd, ändringar vid door close; inga omotiverade RNG-sideffekter.
I. GRAFIK: Flickans P0 förblir tydlig även vid hugg, två monster och båda ljusgröna spetsarna. Mät hur ofta objekt visas vid fyra/fem samtidiga objekt, fält- och väggfärger, M1-rötter och riktad attack. Beslut 18/19 tillåter viss monsterflimmer, men farliga spetsar måste förbli läsbara; numerisk flimmergräns ej fastslagen.
J. ÖVRIGA REGRESSIONER: Åtta rörelseriktningar/diagonal-normalisering, väggstopp, MM:SS, ljud, F2 reset med aktuell dörr-/rank-/monsterstatus, död/frysning, difficulty switch, lång simulering, uppstarts-jitter O01. Kör verkliga varianter med random seeds där det är reproducerbart.
K. NEGATIVA GATES: Ingen ändrad cartridge-arkitektur eller osynlig gameplayförkortning; ingen felaktig koppling till ALFA-F8 B53 eller gammal dörr-PoC1 reset-FAIL. Behåll faktiska kända brister.
4. BEVISLEVERANS
Per prov: identitet (commit, ROM SHA, byggverktyg), sätt att sätta starttillstånd, antal/ID frames, logg över input/RIOT-port, CPU/TIA-state, faktiska SDL-presenterade råbilder/videos, registerdeadlines och bedömningskriterium. Utveckla inte ROM för att få ett bättre resultat. Läsresultat PASS/FAIL/BLOCKED/INCONCLUSIVE/NOT IMPLEMENTED, och redovisa gränser för varje påstående.
Gör särskild jämförelse av faktiskt normalspelsinput mot artificiell state-injektion; det senare är diagnostik, inte bevis för naturlig rankkapning. Separata eventuella PAL och fysisk Atari-test får inte uppges som PASS utan egna körningar.
5. TOTALUTFALL OCH BESLUTSGRÄNS
Godkänn bara precis det som är oberoende provat i exakt ROM. Om till exempel raster, ROM-identitet och syntetisk kapning passerar men naturligt joystickstyrd kapning blockeras, blir helheten PARTIAL/INCONCLUSIVE, aldrig generellt PASS. MAIN VII fattar separat beslut om eventuell promotion, åtgärder eller nytt scope. VERIFICATION II får aldrig mergea, implementera, ändra spelregler eller uppgradera status på egen hand.
Källor:
Svensk verifieringspolicy: Project Source 06_VERIFIERING_TESTKRAV_OCH_ROLLER.md.
MAIN VI förstudie: https://drive.google.com/file/d/1_Xu726ZSYLsqauy4JaKvFMKcpjm4BV9E/view
B53 äldre F8-uppdrag: https://drive.google.com/file/d/1xHxifMmPotLStJPSNtHX9tQ3_oMu7LL0/view
Historisk ALFA-1 PARTIAL: https://drive.google.com/file/d/1Z9-v6ue9cFxcIV73j7b_gvjrsRAyqf1P/view
MAIN VII teknisk analys och Codex-utkast finns i samma Drive-överföringsmapp.
