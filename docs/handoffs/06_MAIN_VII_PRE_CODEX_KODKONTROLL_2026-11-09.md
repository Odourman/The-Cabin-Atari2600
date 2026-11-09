# 06_MAIN_VII_PRE_CODEX_KODKONTROLL_2026-11-09

THE CABIN — MAIN VII | PRE-CODEX KODKONTROLL AV F6-VINRANKOR
Datum: 2026-11-09
Klass: READ-ONLY STATISK KODGRANSKNING + MINNES-/GEOMETRIBERÄKNING.
Ingen källkod ändrad; ingen ROM byggd/körd; ingen ny VERIFICATION II; detta dokument auktoriserar inte implementation.
EXAKT LÄSANKARE
Privat repo: Odourman/The-Cabin-Atari2600
F6-kod med användarens senare monsterstartsbeslut:
experiment/mainvi-monster-start-1s-5to10s-20261108
SHA: d6bfb7c40a8bd0d11a538ad31a6934a3c770da38
Tidigare jämförelse-F6:
experiment/mainv-captured-vblank-budget-20261108
SHA: cf6e7ce6017b54e0c8b0d1d3310818fe4f488ede
1. VIKTIGT NYTT GEOMETRIFYND
Vid kodläsning av experiments/alpha1-two-monsters/src/generate.py rader 31–37:
VINE_COLS=14, x=48..103 i 4-pixelceller, radstarter:
46,54,62,70,78,106,114,122,130,138.
Varje rad är 8 scanlines; kartan täcker alltså y=46..85 + y=106..145 och missar EXAKT y=86..105 (20 bildrader). Hela nuvarande spanet y=46..145 inklusive ändpunkter är 100 bildrader. En helt likformig 8-scanline-karta över detta span kräver ceil(100/8)=13 rader. 12x8=96 bildrader och lämnar fyra bildrader ouppklarade, OM inga särskilda fönsterbryggor/icke-uniforma celler införs.
En naiv karta med 13 rader med start 46,54,...,142 hamnar i y=142..149 i sista raden. Den nuvarande nedre fönsterroten görs av missile M1 (se generate.py rader 80–86: enable y145, disable y165; färg y144). Sista radens överlapp med y145..149 och relationen till det svarta fönstret kan därför INTE antas vara rätt. De exakta cellraderna måste härledas mot stugan, fönstren och TIA, eventuellt med en tekniskt motiverad särskild rotbrygga/partiell rad. Detta är ett olöst design-/implementationsval; ingen av de möjliga radlayoutarna har här godkänts.
2. STARKT KONFLIKTBEVIS I DEN GENERERADE RASTERKERNeln
generate.py rader 59–66 kodar dörrband y87..104 med PF-registerindex:
PF1-vänster=1, PF1-höger=4, PF2-höger=5; DoorPF har nio RAM-byte, vilka väljs av dörrstatus.
rader 71–79 kodar däremot en rankrad med PF2-vänster=2, PF0-höger=3 och PF1-höger=4. Dessa rader tilldelar ramfed med nytt objekt; därmed skulle index 4 (PF1-höger) från dörrbandet ÖVERSKRIVAS om man helt enkelt aktiverade vine_row(y) i samma rad. Fasta rasterfärger skiljer sig också: dörrarna behöver brunt, rankkropparna grönt i samma band. Återbruk av den fristående 4K-PoC:ens hela-skärmen-PF är ingen lösning. Den verkliga uppgiften är att SYNKRONISERA och sammanfoga dörrstatus, rankbitar och färgväxling i samma TIA-linje utan deadlinebrott.
raster.py rader 7–9, 20–58 innehåller PF0/1/2-skrivfönster och en cykelstyrd scheduler som kan kasta "NO SCHEDULE". Detta är en dokumenterad potentiell hårdvara-/deadlineblockerare och måste provas på genererad assembler och i riktig Stella, inte bara i en Python-bild.
3. MATEMATISK RAM-KONTROLL
generate.py rader 9–25 och src/ram.inc visar RamEnd=$F8. RIOT-variabler $80..$F7 = 120 bytes; $F8..$FF = endast 8 bytes utrymme för stack, inte fri kapacitet.
Nuvarande vine-grid 10 rader * 3 PF-byte = 30 bytes, redan del av de 120.
13 rader * 3 PF-byte = 39 bytes, alltså +9 bytes; om inget annat ändras blir RamEnd=$101, vilket bryter direkt mot 128 byte och förstör stacken.
13 rader * 2 radjusterade occupancy-byte = 26 bytes, alltså 4 bytes mindre än nuvarande karta. Det är endast rådata. En 16x12-occupancy =24 bytes från separat PoC täcker inte utan vidare ovannämnda 100-pixelspan med nuvarande 8-scanline-cellskala. En bitström med 14*13=182 bitar skulle rent matematiskt kunna använda 23 bytes, men kräver även korrekt radadressering och avkodning.
KRITISK: Det gamla PF-formatet och dess direkta 3-byte-per-rad-kernelläsning ersätts inte automatiskt av den 26-byte kartan. Här krävs PF0/PF1/PF2-bitar ur en kompakt tabell i rätt rasterfönster. Precomputation kan kräva scratch-RAM, ombyggd kernel, fler ROM-byte eller fler CPU-cykler. Visa allt i en SAMMA-ROM budget (inte i hostmodellen).
4. ENKELVÄGS- OCH ÄGARFÄLLAN
src/vines.inc runt AxeCutHit/AxeCutVine: rankägare väljs via CMP #5 och radindex. När rankorna går över tidigare regiongräns anger en cellrad inte längre vilken ranka som ska kapas. Byt till en verkligt korrekt ägarbestämning och visa på riktigt körbara 6502-fall för BÅDA rankorna över hela kartan.
FindNeighbour väljer närmaste belagda 4-granne utan föregångar/ägaretikett; nuvarande RegionLo/RegionEnd skyddar inom två band. Efter kartutvidgning måste strikt invariant säkerställa två åtskilda enkla, icke-sidoberörande vägar i samma occupancy eller så måste tillräcklig lagring för historik/ägare betalas i RAM och tidsbudget. Roten och den andra rankan får inte försvinna vid kapning.
Återstående givna källankare: row<10 i TestCell/Clearance, Row3/RowTop/RowTopB2, 3-byte-accumulation i CellAddress, RowOfY/ColOfX, AxePresence0–2, RootRow=0/9, GrowMin/GrowEnd=1/5,5/9, RegionLo/End=0/5,5/10. Detta måste behandlas som EN samverkande komponent, inte några lösryckta konstanter.
5. VBLANK, BANK OCH STALE BUILDS
main.asm: VBlankTimer=31 och bankväxling till ToB2Vines; vines.inc: runtime-gate via INTIM med cmp #19 och kommentar om att TryGrow kan gå över kvarvarande VBlank. En ny geometriscrub/ägarkontroll kan få tidsgränsen att överskridas. Låst 262 scanlines i en neutral frame räcker inte för dynamiska svåra tillväxt-/kapningsfall.
main.asm / edge.asm / mid.asm + build.sh visar F6 fyra 4KB banker med gemensamma stubs och bank2 hud + vines + top/bottom raster. MAIN VI:s äldre matchade bygganalys hävdar bank2 CodeEnd=$FF38, ca 72 lediga bytes mot $FF80; det har INTE nyberäknats från d6bfb7 i denna kontroll. Incheckade build/bin/.sym har tidigare visat sig vara stale: ny ROM, ny .sym/.lst och SHA måste höra till samma byggning.
Den fristående 4KB ROM från VINE-GEOMETRY-PoC1 @ e38ad246 använder TVÅ förprogrammerade vägar; dess Python-hostmodell har path-listor som INTE räknats in i kartans 24 bytes. PoC-success visar inte ROM-geometri, tillväxt, retraktion eller F6-pixeldeadlines.
6. SENARE MONSTERBESLUT FÅR INTE TAPPA BORT
combat.inc rader 43–64 i d6bfb7 innehåller startfördelning:
- första slumpvald dörr, 4*16 NTSC-frames (1,067 s),
- andra 19..37*16 frames (5,067..9,867 s),
- befintliga återkomsttimers bevaras.
Detta kodspår är ett senare uttryckligt användarbeslut inom sitt särskilda scope och ska bevaras i framtida F6-kandidat, utan att dess utvecklar-PASS likställs med generell oberoende verifiering.
Observera att befintlig modulo-/överskottsreduktion för andra tiden inte ger helt likformig fördelning om de ingående låga RNG-bitarna är likformiga; inget beslut har krävt likformig fördelning, så DETTA ÄR INGEN BEKRÄFTAD BUGG.
7. AKTIV FÖRBÄTTRING I CODEx-UTKASTET (OM SENARE AUKTORISERAT)
Gör en reproducerbar första checkpoint med exakt fönster-/dörr-/rankkontrakt, härledd cellradlista och en prioriterad TIA-register/scanline-budget. Måste påvisa 8-byte stackreserve eller större och samtliga PF-skrivdeadlines för ett faktiskt integrerat rum. Inom ett sammanhållet uppdrag kan implementatören därefter gå vidare när detta faktiskt är tekniskt möjligt utan nytt numeriskt spelregelbeslut. Om flera grundläggande krav inte kan uppfyllas inom F6/RIOT, stanna med minsta reproducerbara motexempel före någon tyst gameplay- eller mapperkompromiss.
Registrera en separat test som explicit placerar DEN ÖVRE rankans segment på en tidigare nedre regionrad och DEN NEDRE på en tidigare övre regionrad; slå med yxan där. Detta är bästa diskriminerande testet för den hittills hårdkodade rad=>ägare-kopplingen.
Kräv visuell/collision-synkronisering och rätt ägare även på dörrbandets delade PF1R-skrivningar. Maskera inte förlorad dörrgrafik som godkänt rankrendering.
Ingen ny PAL/hårdvaru-PASS och inget officiellt nytt Steg 3C utan oberoende verifiering och separat MAIN-/användarbeslut.
8. EFTERKONTROLL AV PF1-HÖGER OCH MINSTA RASTERBUDGET – 2026-11-09
Källor vid samma SHA d6bfb7c4: src/tables.inc, src/generate.py, src/raster.py, evidence/raster_plan.json, src/vines.inc.
- Byteprov direkt ur tabellerna: DoorTable1 0,0,7,7; DoorTable4 0,0,0,0; DoorTable7 0,0,0,0. Rankkolumnerna c12 och c13 i src/generate.py använder ColMask=$80 respektive $40. Alla dörrbyte AND $C0 = 0. Bitvis kombination av aktiva dörr- och rankbitar utan geometrisk kollision är därför en MÖJLIG optimeringsväg för dessa celler.
- Raderna 87–104 är mittkärna med cap=59, start=3; den befintliga schemaläggaren har GRP0 8 cykler. Med FÖRESLAGNA dynamiska dörr+rank-källor i samtliga sex PF-register är minimikostnaden PF0-vänster 5 + PF1-vänster 7 + PF2-vänster 7 + PF0-höger 7 + PF1-höger 7 + PF2-höger 7 = 40, plus GRP0 8 och två COLUPF à 5 = 10. Med start c3 når man tidigast c61, alltså TVÅ cykler för sent för c59 innan övervägande av enskilda skrivfönster. Detta är ett matematiskt motexempel mot NAIV kombination i aktuell scheduler, inte mot optimerad Atari-implementation.
- Detta kräver optimerad kod/andra källa/förladdning eller annan verifierad rasterstrategi. Enbart OR av PF1R-värden löser inte tidsgränsen. Kontrollera att värden byggs och uppdateras vid rätt rank- och dörrgränser.
- Ägarskap: en occupancy-bitkarta lagrar bara om en cell är belagd, inte vilken ranka som äger den. Utan ett ägarformat måste algoritmen härleda ägarskap (t.ex. via uppmätt rotansluten väg) på en tid som tillåter OMEDELBART snitt. Ett extra andra 16x13-bytepars ägarfält skulle ensamt ta ytterligare 26 bytes och överskrida dagens RAM-budget utan omfördelning. Ingen metod är ännu bevisad i ROM.
- Ingen 6502-byte eller RAM har ändrats, och ingen emulator/profilering har utförts i denna kontroll.
9. SPELREGELSKONTROLL: DIREKT KAPNING OCH PASSAGE
Master Spec v1.1 §8: "Ett enda giltigt yxhugg mot en fri rankdel kapar direkt" och "Bara delen bortom snittet försvinner". Det är en högre beslutskälla än F6:s provisoriska implementation.
Statisk kod på d6bfb7 i vines.inc: AxeCutHit sätter en CutCell-markör, och under samma/efterföljande VBlank anropas RetractStep högst två gånger per frame om INTIM-villkoren klaras. RetractStep tar bort EN cell varje gång. En längre avkapad distaldel kan således kvarstå i VineMap och vara kollisionsaktiv under flera frames. Ingen ny Stella-körning bekräftar exakt observerad effekt. Detta är en KONKRET SEMANTISK RISK; "begärd kapning" eller att flaggan satts är inte samma sak som verifierat omedelbart bortfall av hela svansen. Framtida F6-integration behöver mätbar same-frame-kontroll och separat åtgärd eller MAIN-beslut vid verklig konflikt.
Master Spec §8 säger också att generösa avstånd och möjliga monsterpassager krävs, ingen blockerad dörr eller permanent säker zon. Källan säger uttryckligen att lokala clearance-regler inte garanterar global sammanhängande passage. Riktad seed-reachability ska därför användas som diagnostik, INTE som tyst auktorisering av nytt globalt pathfindingvillkor.
Detta är ytterligare ett skäl att inte kalla full integration eller oberoende PASS redan bestämd.
10. MINSTA MODELLPLAN VID ZERO-PAGE-LÄSNING (INGEN ROM BYGGD)
Utifrån raster.py och den lästa evidence/raster_plan.json: med originalkostnaderna 5,7,7,7,7,7 för PF0L,PF1L,PF2L,PF0R,PF1R,PF2R plus GRP0=8, COLUPF grön=5 och brun=5 hittas ingen giltig allokering inom c59 från c3, där varje uppgift dessutom måste sluta i sitt särskilda skrivfönster och padding får inte vara en enda cykel.
Enbart PF1R och PF2R får kostnad 6 i kandidaten: tiderna c8 PF0L, c15 PF1L, c23 GRP0, c30 PF2L, c35 COLUPF grönt, c42 PF0R, c48 PF1R, c54 PF2R, c59 COLUPF brunt. Det är en beräknad modellplan inom gällande fönster. Den kan motsvara 6502 zero-page LDA + TIA STA snarare än abs LDA + STA men kräver korrekta källdata på rätt adresser och verkligt fungerande genererad assembler.
HÄR AVSLUTAS DEN STATISKA FÖRBEREDELSEN: nästa betydelsefulla gräns är ett separat uttryckligt auktoriserat Codex/ROM-uppdrag och därefter oberoende verifiering. Behåll skiljelinjen research != implementation != Verification.
KÄLLFILER (pinnade till samma SHA)
https://github.com/Odourman/The-Cabin-Atari2600/blob/d6bfb7c40a8bd0d11a538ad31a6934a3c770da38/experiments/alpha1-two-monsters/src/generate.py
https://github.com/Odourman/The-Cabin-Atari2600/blob/d6bfb7c40a8bd0d11a538ad31a6934a3c770da38/experiments/alpha1-two-monsters/src/vines.inc
https://github.com/Odourman/The-Cabin-Atari2600/blob/d6bfb7c40a8bd0d11a538ad31a6934a3c770da38/experiments/alpha1-two-monsters/src/combat.inc
https://github.com/Odourman/The-Cabin-Atari2600/blob/d6bfb7c40a8bd0d11a538ad31a6934a3c770da38/experiments/alpha1-two-monsters/src/main.asm
https://github.com/Odourman/The-Cabin-Atari2600/blob/d6bfb7c40a8bd0d11a538ad31a6934a3c770da38/experiments/alpha1-two-monsters/src/raster.py
https://drive.google.com/file/d/1_Xu726ZSYLsqauy4JaKvFMKcpjm4BV9E/view
