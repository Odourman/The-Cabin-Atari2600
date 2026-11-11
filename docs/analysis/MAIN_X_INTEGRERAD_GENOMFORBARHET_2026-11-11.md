# THE CABIN — MAIN X, sammanhållen genomförbarhetsprövning
Datum 2026-11-11. **ANALYS/RESEARCH ENBART — ingen ROM-implementation, ingen merge, ingen promotion, ingen oberoende Verification-PASS.**

## Mandat och authority
Användaren har efter 11 november godkänt att teknisk analys och hosttester genomförs för att bedöma om de nyss förenklade designkraven gör spelet genomförbart. Det är **inte** tillstånd att ändra officiell kod eller göra en ny kod-PoC. Senare uttryckliga MAIN X-beslut går före äldre motsägande kanon. I övrigt gäller [Master Spec v1.1](https://drive.google.com/file/d/1ZIA4H784vfvYRlkN-x5nFxulKv--ANry/view), audit 1–50 och [senare rankkapningsbeslut 9 nov](https://docs.google.com/document/d/1IFQUsFNPV9oKLKe5TxQwqAt1_zOHEQhqMAAJaFarSNE/edit). Tidigare [Issue #13](https://github.com/Odourman/The-Cabin-Atari2600/issues/13) är *separat men beroende* 13A-4 på gamla tvåregioners rankrepresentation; duplicera inte arbetet.

Teknisk bas: **F6** experiment commit `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`, särskilt `experiments/alpha1-two-monsters/src/{main.asm,ram.inc,vines.inc,combat.inc,tables.inc}`, äldre PoC #12 commit `54a5f090a50b8eab7adfb1261380c18e5ea0cc0d`, MAIN IX 13A-1/2/3 och MAIN X 13A-resultat. Officiell main och godkända Steg 1/2 orörda.

## Bindande design som ska analyseras — inte ändras
1. Högst **två monster**, ett per dörr. **Ingen** enmonster-ändring.
2. Två oberoende rankor som får växa över **hela tillåtna gemensamma golvytan**; avstånd från varandra, egen kropp, väggar och dörröppningar; spelbara passager. Exakta koordinater är ännu inte mätta för den nya fulla kartan.
3. Rankor är helt **enfärgade gröna**, inklusive spets. Spetsens form och färg ändras **aldrig** mellan farlig/ofarlig. Endast spetsen kan fånga; kroppen blockerar men fångar inte.
4. Efter kapning/escape har **varje** ranka egen **2–3 s ofarlig återhämtning utan synlig eller hörbar aktiveringssignal**; därefter farlig och tillväxt. Ingen gemensam grace.
5. **Båda spetsarna måste vara stabilt synliga utan flimmer**. **Monster och rankkroppar får flimra.** Flickan, yxa och HUD kräver fortfarande spelbar synlighet. Enfärg betyder **inte bevis** att separat spets-P1 kan tas bort.
6. Rankklipp tar bort träffad cell + allt distal suffix **omedelbart**, med konsekvent render **och** collision samma uppdatering. Inga faser av långsam retraktion.
7. Varje dörr är **ett enda streck**, fäst med ena änden i sin sidovägg. Öppnas **90° rakt in** i stugan, inte diagonalt. Öppet dörrblad saknar egen golvkollision; när flickan nuddar öppna dörrens beröringszon stängs den automatiskt, och befintlig timerregel består.
8. Hållen FIRE tillåter normalt autoattack. **Under fångst bara separata knappkanter**; monsterträff prioriteras före frigörelseräkning; tre giltiga kanter frigör.
9. **NTSC först, PAL senare**. Normal **F6 först**; F6SC/extra kassett-RAM får **utredas som reserv efter visat behov**, inte implementeras utan separat uttryckligt beslut.

## Kontrollerade befintliga hinder (inte PASS)
- Gammal `vines.inc` hanterar en ranka per band (rader 0–4 respektive 5–9), och upp till två `RetractStep` per frame. **Uppfyller inte nya fulla golvytan eller atomär suffixkapning.**
- `main.asm`: `MonsterCount=2`. `ram.inc` RIOT variabler $80..$F7 = 120 byte; $F8..$FF stack reserverad. `combat.inc` P1 renderfaser 0/1 monster, 2/3 spetsar, 4 yxa, samt fyra dörrtillstånd i PF-tabeller. Ej fri P1/GPU-kapacitet.
- Äldre PoC #12 rapporterar cirka **4 493–4 509 CPU-cykler** sammanhängande VineLogic vid lång kapning, vilket överskred ungefär **2 000-cykler VBLANK-fixtur**, samt 5 världsstate-mismatches och stale `GirlBlock`. Ett riktat fall nådde 262 rader men full scope var **BLOCKED**.
- Äldre MAIN X-hostmodell visade 2 839 tillåtna geometriska prefix per gammal separat region och max 30 celler/11 raka segment i en överapproximation. **Denna bound gäller INTE den nya gemensamma kartan.**
- 13A-3:s 14 loggspår/25 408 frames max 3 segment är **INCONCLUSIVE** för värstafallslängd.

## Analysarbete: i beroendeordning
**T1 – Definiera testgeometri.** Bygg transparent symbolisk modell för en gemensam karta från den godkända grafiken och vägg-/dörr-/fönsterpositionerna. Beskriv exakta avstånds- och global framkomlighetskriterier; skilj konstaterade canonkrav från valda testvärden. Blockera slutsatser om full längd om koordinater saknas. Ingen dold områdesbegränsning.

**T2 – Rankrepresentation och same-frame cut.** Bygg på men duplicera inte Issue #13. Jämför förlustfri bitmap+ordningshärledning, packad 2-bitars stegväg, segment/hybrid eller annat; två oberoende ägarskap på delad golvyta. Redovisa RAM inklusive stack/cache och worst-case CPU; robust snitt med identisk render/collision/caches/per-ranka-spetsstate i samma logiska uppdatering. Försök falsifiera antaganden.

**T3 – Grafik.** Jämför konkret två stabila enfärgade spetsar utan separat P1 mot en alternativ faktisk rastermetod; testa båda spetsar på samma scanline, nära brun vägg, samtidigt med två monster, yxa och HUD. Monster/kropp får flimmer; mät högsta osynlighetssträcka. Testa att en dörrlinje svänger 90° från ett fast gångjärn, spegelvänd höger/vänster. Ej att byta spelregler för att få en bild.

**T4 – Bildrute-/minnesbudget.** End-to-end budget för 262 NTSC-rader, varje värsta samtidiga event (dubbel tillväxt/kapning, fångst, monsterkontakt, dörr, tid och game reset). Kalkyl F6 först och separat F6SC som reserv. Extra RAM löser inte automatiskt CPU- eller TIA-färg-/PF-deadline.

**T5 – Plan för senare isolerad ROM-PoC.** Först när analysen visar en falsifierbar strategi, lämna ett *förslag* till separat uttryckligt tillstånd, separat från officiell main. En verklig PoC kräver källor, ROM SHA-256, DASM LST/SYM, Stella timing, world-state-differential och senare oberoende VERIFICATION II.

## Bevisgrindar och leverans
Rapportera T1–T5 i en matris: `PASS`, `FAIL`, `INCONCLUSIVE`, `NOT IMPLEMENTED` per versionsankare, exakt test och scope. Dokumentera originalkällor/kommandon, RAM/ROM och maximal cykelkostnad (uppskattad vs 6502-/Stella-mätt separat), reproducerbara hosttester med kod+resultat samt motexempel. Vid konflikt mellan teknik och speldesign: lämna ett tydligt ändringsförslag till MAIN, ändra inte själv.

**Hård STOPP:** Ingen ny spelkod, inga kompileringar som utger sig för ny full ROM, ingen hardware mapperändring, ingen ny gameplayregel, ingen PR-merge/promotion eller Verification-PASS inom denna order. Ett GitHub-issue är inte en automatisk Codex-körning; använd denna vanliga Git-fil som uppdragskälla om Issue API ger 403.

## Preliminär MAIN X-bedömning 2026-11-11
Grafikkraven är mildare, men samlad teknisk genomförbarhet är ännu **INCONCLUSIVE**. Högsta hinder: atomär suffixkapning i CPU-budget; ny global path- och passage-modell; två stabila spetsar under full rasterbelastning. Ytterligare kreativa kompromisser rekommenderas **inte** innan analytiska motbevis finns.
