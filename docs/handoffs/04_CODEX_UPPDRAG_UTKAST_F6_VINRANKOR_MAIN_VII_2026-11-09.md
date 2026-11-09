# 04_CODEX_UPPDRAG_UTKAST_F6_VINRANKOR_MAIN_VII_2026-11-09

THE CABIN — MAIN VII | FÖRBERETT CODEX-UPPDRAG: F6-VINE-INTEGRATION-01
Datum: 2026-11-09
STATUS: UTKAST. EJ AUKTORISERAT FÖR IMPLEMENTATION. Det här dokumentet får INTE köras som Codex-instruktion förrän användaren uttryckligen godkänner just detta scope. Förberedelsearbetet ändrar inte ROM.
MÅL EFTER SEPARAT AUKTORISATION
Leverera en verkligt körbar, isolerad 16 KB NTSC/F6-experiment-ROM där The Cabins redan existerande stuga, spelare, monster, dörrar och yxa samexisterar med två VINRANKOR som använder en gemensam sammanhängande geometrirepresentation över gamla mellanrummet y=86–105. Det skall finnas naturlig 6502-tillväxt, verklig rank-identifiering och kapning/retraktion/återväxt. Detta är ett fokuserat integrationsprov, inte ett nytt officiellt Steg 3C, inte en merge eller godkännande av allt gameplay.
MOTTAGARE OCH ROLLER
Codex / ROM DEVELOPMENT: programmerar, bygger, kör sina egna utvecklartester efter uttryckligt beslut. MAIN VII: avgränsar och tar emot. VERIFICATION II: självständig senare exekvering av exakt levererad ROM, om särskilt beställt. GRAPHICS: teknisk rådgivning vid visuell konflikt. Tillstånd överförs inte mellan roller.
OBLIGATORISKA KÄLLOR OCH VERSIONER
1. Läs först MAIN VII:s 00–03 i Drive:
https://drive.google.com/drive/folders/1txgNI6OK3uwFNnn_B_LmDhrRyAARbVDO
2. Läs den tekniska integrationsanalysen "03_TEKNISK_INTEGRATIONSANALYS_VINRANKOR_MAIN_VII_2026-11-09".
3. Läs original Master Spec v1.1, frågeaudit och senare visuella beslut. Codex får inte tolka en researchhypotes som en ny regel.
4. Rekommenderad exakt SOURCE BASE, om användaren auktoriserar den: experiment/mainvi-monster-start-1s-5to10s-20261108 @ d6bfb7c40a8bd0d11a538ad31a6934a3c770da38. Detta bevarar användarens senare beslut om första monster ca 1s, andra 5–10s och slumpad dörrordning. Compare mot den äldre F6-basen cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede. Använd ALDRIG en flytande branch-HEAD i stället för SHA utan ny MAIN-kontroll.
5. Den redan existerande 16x12-PoC @ e38ad246ec34adfa57fadd954ba9bf9dc05ce3f3 visar enbart en fristående 4K-raster med SCRIPTED paths och en PYTHON-hostmodell. Kopiera inte dess path-listor utan RAM-budget.
UTTRYCKLIG ÄNDRINGSYTA FÖRST EFTER GODKÄNNANDE
Skapa EN NY isolerad experimentgren från vald och pinad SHA, t.ex. experiment/mainvii-f6-vines-integration01-20261111. Modifiera enbart relevanta källor/generator/tester under experiments/alpha1-two-monsters/ samt isolerade CI- och evidensfiler som krävs för denna implementation. Berör inte main, frysta baselines, PR #9/#11, ursprungsgrenarna eller originalcanon. Försök INTE smyginföra F6SC, Superchip, annan mapper eller spelregler.
ICKE FÖRHANDLINGSBARA FUNKTIONER
- Två icke-grenade långsamma rankor från exakt de två svarta fönstren. Möjlighet att gå över gamla regiongränsen. Ingen fri flytande, osammanhängande rankkropp.
- Gemensam karta med konsistent cell-index/ägarskap för TestCell, collision, rendering, tillväxt, yxkapning, retraktion, rot och båda spetsarna.
- Fixa fällan i gamla AxeCutHit (ägare via row<5) och gamla FindNeighbour (söker utan explicit ägarinformation). Visa invariantbevis ELLER faktisk alternativ datastruktur med uppmätt RAM.
- Monsterprioritet framför rankträff; hugg tar bara EN måldel enligt redan beslutade regler. Ranka förlorar bara delen bortom snittet och kan växa om från kvarvarande rotväg. Fångst blockerar rörelsen direkt; frigörelse med tre SEPARATA FIRE-tryckningar, inte hållen autoattack. Icke-fångande ranka fortsätter växa.
- Ingen ranka får växa genom vägg/dörr/monster eller skapa osynligt hinder. Alla fyra dörrlägen bevaras visuellt med rätt form/status och timing. Flickan/monster kolliderar med samma cellvärld som visas.
- Behåll MM:SS, död/reset, ljud, 8-vägs P0/rörelse, monster 1–5 tålighet och slumpade initiala monsterankomster enligt senare användarbeslut. Ändra inte obestämda numeriska canonpunkter.
- Grön kropp, ljusgrön hotande spets; minimera flimmer praktiskt, men ingen nolltolerans enligt användarbeslut 17–19. Flickan måste vara tydligt följbar.
GODTAGBAR TEKNISK FRIHET
Mät och föreslå 16x12, 16x13 eller annan faktiskt härledd grid inom befintliga x/y-väggar, dörrband och fönster. Detta dokument väljer INTE exakta cellrader. En rå 16x12-karta är 24 bytes men kan behöva fler runtime-/PF-byte; uppmätta bytes och cykler avgör. ROM-tabeller får organiseras om inom standard F6 om det är bygg-/banksäkert och fullständigt redovisas. Använd en testbar tvåfasmodell (host/oracle + 6502) där varje funktion som kallas 'implementerad' måste finnas i själva 6502-ROM:en.
SAMMANHÄNGANDE ARBETSFLÖDE UTAN MIKROGRINDAR
A. Reproducera exakt base-ROM från vald commit. Om incheckad build/ och återskapad .sym/.lst skiljer sig, dokumentera och använd färskbyggda symbolvärden; exportera även originalhash.
B. Bygg pixel-/gridkontrakt med båda fönstrens rotankare, y=86–105 och dörrgrafikens PF-registerdeadline. Kodkontroll: nuvarande relevanta span y=46..145 är 100 bildrader; 12 uniforma 8-pixelrader täcker endast 96, medan 13 rader kan överlappa nedre M1-fönsterroten som aktiveras vid y145. Härled, prova och dokumentera exakt cellradlayout och rotbrygga i det riktiga rummet före implementation. Visa kartformat och värsta RAM/stack/ROM. Kontrollera inga implicita 180-gradersböjar, loopar, sidokontakter eller fel ägare.
C. Implementera inom isolerad F6-kandidat, med dynamisk tillväxt, naturlig kapning och korrekt rendering i den verkliga stugan. Om den tekniska vägen misslyckas, bevara sista fungerande kompilering och rapportera blockerare utan att byta mapper/regler.
D. Kör separata logik-/seedprov, riktig Stella 6.7.1 med verklig joystick/fire eller redovisat likvärdigt input, och timing-/pixel-/flimmerprov på den IDENTISKA ROM. Skilj styrharness-FAIL från spelkod-FAIL.
E. Leverera ett enda komplett paket, inga automatgenererade nya beslut.
MÄTBARA GATES FÖR DEVELOPER-LEVERANS (INGEN OBEROENDE PASS)
G1: ROM 16 384 byte F6 utan extra RAM, SHA-256, fyra bankfiler, .sym/.lst från samma build, källcommit och reproducerbart bygge.
G2: Ingen RAM/stackkonflikt; faktiskt stack-high-water och minsta VBlank-marginal redovisade, ingen dold stackövertramp. Beräkna mest belastade bank (särskilt bank2). PRE-CODEX-FYND: nuvarande 10x3 PF-byte = 30 RAM-byte. En naiv 13x3 =39 (+9), vilket skulle driva nuvarande RamEnd=$F8 till $101 och därmed bryta RAM/stack. En 13x2 radjusterad bitkarta =26 bytes, men avkodning till 3 PF-register inom tidsdeadline är ännu inte bevisad. Kräv samma byggets reella budget, inklusive temporärer.
G3: För riktade och långa NTSC-fall: 262 skanningsrader efter uppstart, register/PF-skrivningar före verkliga pixeldeadlines. Förklara initiala uppstartsavvikelser separat.
G4: Minst två dynamiska rankor i samma karta, passage genom gamla y=86–105 och korrekt egna fönsterankare, samt dokumenterad cell->pixel->collision-konsistens. SÄRSKILT: generate.py väljer dörrbandets PF1-höger vid registerindex 4 (y87..104), vilket dagens vine-row-logik också överskriver med rankbitmap vid index 4. Implementera och testa en verklig samtidig komposition av dörrbit och rankbit/färg med korrekt rasterdeadline; ingen förlorad dörrstatus accepteras.
G5: Riktig 6502-kapning av båda rankor vid rot-nära, mittsegment, spets-nära samt efter 90-graderssväng och återväxt. DISKRIMINERANDE TEST: träffa en ÖVRE rankas förlängda cell på en rad i det tidigare nedre bandet, och en NEDRE rankas cell på en rad i det tidigare övre bandet, med riktig owner-bestämning i 6502; den andra rankan får inte påverkas. En gammal radjämförelse row<5 är uttryckligen ogiltig. Video/log och state snapshot.
G6: Monsterföre-ranka-prioritet, spelarblock/fångst, tre presskanter, dörrars fyra lägen, två monster, MM:SS, ljud, reset och senare beslutade första monsterankomster regressionstestade där relevant.
G7: 2-monster + 2-spets + yxa + P0 samtidig belastning. Redovisa visuella bortfall och faktisk upptäckbarhet över tidssekvens. Farlig spets får inte osynliggöras eller skymmas utan explicit beslut.
G8: Resultat per krav i PASS / FAIL / NEEDS_REVIEW / NOT IMPLEMENTED; all tveksamhet öppet redovisad. Ingen generell 'färdig' eller 'fullt verifierad' etikett.
STOPP OCH ÅTERRAPPORT
Vid CPU-/TIA-budgetbrott, RAM/stacköverlap, otillräcklig korrekt väginvariant, osynligt farligt objekt eller nödvändig gameplay-/mapperändring: STOPPA just den blockerade vägen. Leverera minsta reproducerbara tekniska motexempel, identifierat ROM/SHA, kodrad och föreslagna alternativ. Växla inte till F6SC eller ändra reglerna på egen hand.
Leverera URL till privat GitHub-commit/experimentgren och Google Drive-arkiv med ROM, komplett kod/build/lst/sym, manifest, testinstruktioner, binärhash, råbilder/tidssekvenser och fel-/PASS-matris. Håll alla gamla källor kvar. Ingen PR-merge, main-commit, promotion, officiell Step-3C eller oberoende PASS.
När leverans finns: STOPP → MAIN VII; MAIN avgör separat om VERIFICATION II får en exakt, läsbaserad testorder.
Detta är ett förberett UPPDRAGSUTKAST. Själva genomförandet kräver en senare uttrycklig användarauktorisation.
