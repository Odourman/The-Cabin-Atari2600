# Grand Unified – lösningsmatris

58 ursprungliga områden + 4 nya. Uppmätt resurskostnad avser uttryckligen isolerad diagnostik; okänd är inte noll. V01–V12 är rekommendationer till ansvarig roll, inte övertagande av godkännande.

## G01 – Kvarstående monsterflimmer.

- **Klassificering:** Förbättring, uppmätt begränsning
- **Evidens:** GFX1 RR3, 617 dubbla/112 tredubbla frames; service ≠ synlighet
- **Rekommendation:** Behåll RR3; villkorad delning enbart vid pixelverifierad geometri
- **Resurskostnad:** RR3 befintlig; delning RAM/ROM obudgeterad
- **Risk:** Osynlig fiende vid klippning, falska kopior
- **Implementationsplan / ägare:** GRAPHICS: jämför pixelmask och max osynlighet per objekt i normal/dual/corpse

## G02 – Ökat yxflimmer under samtidig monsterkonkurrens.

- **Klassificering:** Förbättring, ej fri kanal
- **Evidens:** M0-optimalt XOR1027/10596 referenspixlar; färgdelning P0
- **Rekommendation:** Behåll exakt P1-yxa, pröva selektiv M0 endast vid exakt form/färg
- **Resurskostnad:** M0-probe 75 cykler inkl tail, 8 sidor tabeller, ej fullgame
- **Risk:** Fel färg, riktning, hitbox-intryck
- **Implementationsplan / ägare:** GRAPHICS: alla faser/positioner, M0-off kontroll, ingen acceptans om avvikelse

## G03 – Nio återstående kantfall med bortkastade spriteintervall.

- **Klassificering:** Konstaterad GFX1 kantavvikelse
- **Evidens:** GFX1 648 edge; 99 återvunna, 9 residualer GirlY1 aim3
- **Rekommendation:** Pixeloracle av verklig mask efter klipp; fallback båda monster rättvist
- **Resurskostnad:** Prova masktabell 8–32 B; exakt bankmarginal måste mätas
- **Risk:** Logisk mask ej samma som TIA-pixel
- **Implementationsplan / ägare:** HEALTH: 9 residualer och negativa kontroller, jämför TIA mask

## G04 – Begränsad samtidig visning av två monster.

- **Klassificering:** Hårdvarubegränsning men villkorat möjlig
- **Evidens:** Två originalmasker P1 exakt i CONFLICT; 27/617 kopieavstånd
- **Rekommendation:** Normalbredd exakt packning, NUSIZ 16/32/64; fallback RR3
- **Resurskostnad:** 16 B/pose ersätter 16 B; code schedule 74/75c test, full kostnad okänd
- **Risk:** Fasta avstånd, oönskad kopia
- **Implementationsplan / ägare:** GRAPHICS: bred position sweep, jämför RESP1; växla säkert

## G05 – Streckad rankgrafik.

- **Klassificering:** Förbättring
- **Evidens:** GFX1 vägg/rank växelrader; kontinuerlig PF1 i konfliktprobe
- **Rekommendation:** Behåll PF för kollisionstrogen visning; separata PF0 vägg-/PF1 ranklägen
- **Resurskostnad:** 2×7 c PF1, färg 8c; PF0 oberoende 14c strukturprobe
- **Risk:** Färgdeadline och PF1 4-clock grovhet
- **Implementationsplan / ägare:** GRAPHICS: all rankgeometri, vägg/dörr, mät sammanhängande pixelkedja

## G06 – Konkurrens mellan levande och döende monster.

- **Klassificering:** Förbättring
- **Evidens:** 790 frames levande+corpse i lane; corpse mask/färg exakt 4 probes
- **Rekommendation:** Prioritera levande; dela med corpse om legal; annars RR enligt skyddad regel
- **Resurskostnad:** Två COLUP1 writes 10c, fast M0 test 74c; ingen RAM allokering än
- **Risk:** Corpse tar farlig fiendes slot
- **Implementationsplan / ägare:** GRAPHICS: blandade stun/HP, båda corpsefärger, mask/duplikat

## G07 – Yxans beskärning nära väggarna.

- **Klassificering:** Förbättring/känd residual
- **Evidens:** 432 fasefixtures +648 edge; 108/432 saknar vit yxa, originalklipp kan vara rätt
- **Rekommendation:** Referens exakt klippning; testa mot attackrectangle separat
- **Resurskostnad:** M0 klipp per row min1 clock, tabellkostnad/ROM okänd
- **Risk:** Synlig/hitbox diskrepans; ändra ej kollisionsgeometri
- **Implementationsplan / ägare:** GRAPHICS/VERIFICATION: alla kanter, 8×6×9 + täta y1

## G08 – Optimal schemaläggning vid dynamiskt förändrade objektbehov.

- **Klassificering:** Förbättring
- **Evidens:** RR och age max2 miss, weighted max6, bounded max3 i abstrakt lane
- **Rekommendation:** RR3 som default; age endast om bevisat 2-miss cap och billig
- **Resurskostnad:** Tre ages 3B naivt, packning 1B möjlig ej fri; overhead okänd
- **Risk:** Riskprioritering kan svälta yxa
- **Implementationsplan / ägare:** HEALTH: adversarial demand exhaustive samt native mask

## G09 – Asymmetrisk monsterprioritering vid återanvändning av tomma spriteintervall.

- **Klassificering:** Konstaterad asymmetri
- **Evidens:** GfxAxeEmpty väljer slot0 före slot1
- **Rekommendation:** När helt klippt yxa: nästa live enligt senaste faktiska service, inte alltid0
- **Resurskostnad:** Ev 0 permanent RAM via MonDir; exakt code bytes/c ej mätt
- **Risk:** MonDir alias, off-by-one
- **Implementationsplan / ägare:** HEALTH: permutation, max miss, inga logic-ändringar

## G10 – Zombieanimationernas rörelsekvalitet.

- **Klassificering:** Skyddad förbättringsmöjlighet
- **Evidens:** Pose5/6/12 har endast $3C support; exakt packning
- **Rekommendation:** Bevara godkänd pose, fase och spegling
- **Resurskostnad:** 16B/pose packad ersättning, 0 net i isolerad tabell
- **Risk:** Fel anchor +4, ändrad gait
- **Implementationsplan / ägare:** GRAPHICS: alla gaitfaser, jämför original pixelmask

## G11 – Flickans animationsövergångar.

- **Klassificering:** Verifieringslucka
- **Evidens:** P0 girl stabilt skyddad i bas; M0-off test ingen annan färgdiff
- **Rekommendation:** Bevara girl animation, lås vid FIRE och swing; test övergångar
- **Resurskostnad:** 0 ändring föreslagen; P0 delad färg
- **Risk:** VDEL eller HMOVE flyttar girl
- **Implementationsplan / ägare:** VERIFICATION: P0 mask, gång/still/dead/door transitions

## G12 – Yxans rörelsebåge och visuella återkoppling.

- **Klassificering:** Förbättring, skyddad 8-aim
- **Evidens:** 72 grupper exakt samma axe-mask över 6 faser i test
- **Rekommendation:** M0 är ej likvärdig; behåll original 8 aim och form
- **Resurskostnad:** Ingen ny yxanimation godkänd; fler faser kräver ROM/CPU
- **Risk:** Nya visuella signaler utan ny hit
- **Implementationsplan / ägare:** GRAPHICS: visuell läsbarhet, synkronisera fas mot hit frame

## G13 – Visuell tydlighet vid monsterträff, stun och död.

- **Klassificering:** Förbättring
- **Evidens:** Native corpse $18/$06 och svart mask korrekt i fixture
- **Rekommendation:** Bevara stun/knock; särskilj corpses endast med godkända färger
- **Resurskostnad:** 10c färgväxling i specialprobe
- **Risk:** Död fiende felaktigt ses som aktiv
- **Implementationsplan / ägare:** GRAPHICS: 18 stunfaser/kill, exakt live/corpse färg

## G14 – Rankornas tillväxtriktning och spetsar.

- **Klassificering:** Förbättring
- **Evidens:** GFX1 pathtabeller och PF1-konfliktprototyp
- **Rekommendation:** Testa cellspets/förankring, ingen ny kollisionsgeometri
- **Resurskostnad:** 4-clock PF steg; segmentavkodning ej budgeterad
- **Risk:** Spets lösgör sig, ändrad form
- **Implementationsplan / ägare:** GRAPHICS: alla riktningar, maximum length, growth/cut

## G15 – Rankornas visuella form.

- **Klassificering:** Förbättring
- **Evidens:** PF1 kontinuitet, modellbegränsning; full rank ej verifierad
- **Rekommendation:** Precompute små segment per radklass, kontrollera pixelkedja
- **Resurskostnad:** 192B per stream om naiv, överskrider ledig RAM; måste komprimera
- **Risk:** Väggfärg/tip och kollision glider
- **Implementationsplan / ägare:** GRAPHICS: samtliga bansegment och möte mellan rankor

## G16 – Färgkontrast och läsbarhet.

- **Klassificering:** Förbättring/krav
- **Evidens:** Svart P1, gul P0 $1E, vit yxa $0C, grön $C6; M0 delad
- **Rekommendation:** Ingen palette ändring utan MAIN; mät lokal kontrast och mask per display
- **Resurskostnad:** COLUP0 växling +5c minst, inte alltid deadline möjlig
- **Risk:** CRT/lcd och färgskift i flickan
- **Implementationsplan / ägare:** GRAPHICS: objektöverlagring och human test av kontrast

## G17 – Dörrarnas visuella status.

- **Klassificering:** Skyddad mekanik/visualisering
- **Evidens:** STRUCTURE oberoende PF0 hål i två sidor; inte final dörrart
- **Rekommendation:** Behåll dörrstatus, zonkernel test oberoende två dörrar
- **Resurskostnad:** 14c extra PF0 i 74c fast-M0 probe; full dörrblad ej visat
- **Risk:** Dörrens logiska flagga ej rätt visad
- **Implementationsplan / ägare:** GRAPHICS: alla fyra statuskombinationer och öppningsframe

## G18 – Game Over-presentation.

- **Klassificering:** Verifieringslucka
- **Evidens:** GFX1 death fixtures 9; no production change
- **Rekommendation:** Bevara aktuell resultatskärm; timing och audio regression
- **Resurskostnad:** 0 bytes för rekommendation; test separat
- **Risk:** Äldre canon konflikt, ingen automatisk omdesign
- **Implementationsplan / ägare:** VERIFICATION: 0–255 Dead, poäng, reset, båda modes

## G19 – Övergångar mellan spelets olika tillstånd.

- **Klassificering:** Verifieringslucka
- **Evidens:** GFX1 native + death fixtures; startup 11 lines probe ej mature
- **Rekommendation:** Explicit render mode reset NUSIZ/GRP/VDEL/REFP/HMOVE
- **Resurskostnad:** Register reset 3c/write plus setup; branch budget
- **Risk:** Ghost sprites mellan zoner/frames
- **Implementationsplan / ägare:** HEALTH: adversarial mode changes, latch and bus checks

## S01 – Effektiva strategier utan dörrstängning.

- **Klassificering:** Konstaterad strategi, inte bug
- **Evidens:** LAB III native 5 min no door, 196 kills
- **Rekommendation:** Behåll dörrfri strategi möjlig; balansera utility, inte tvinga
- **Resurskostnad:** 0 code för forskningsrekommendation
- **Risk:** Oracle ≠ human, överstraff
- **Implementationsplan / ägare:** ROM DEV: separata paramaterarmar efter MAIN; no-door policy och mänskliga tester

## S02 – Repetitiv rankhantering.

- **Klassificering:** Förbättring
- **Evidens:** LAB III 437/60 rank/monster hits i mixed; Regrow56/84 sänker belastning
- **Rekommendation:** Jämför 56/84 i båda modes
- **Resurskostnad:** Två konstanter, potentiellt 0 B delta om gemensam; modebranch kostnad okänd
- **Risk:** Längre återhämtning kan trivialisera
- **Implementationsplan / ägare:** ROM DEV: parade seeds, rank hits/exposure, håll övriga byte frysta

## S03 – Samspelet mellan monster, dörrar och rankor.

- **Klassificering:** Förbättring
- **Evidens:** LAB III full model, 92 valda door states path; inte globalt
- **Rekommendation:** Separera door/HP/recovery ablation; designconstraint strict FIRE
- **Resurskostnad:** Ingen ny mekanik nu
- **Risk:** Parameterinteraktion, selektionsbias
- **Implementationsplan / ägare:** ROM DEV: faktoriell jämförelse först efter delresultat

## S04 – Expert kan vara för svårt.

- **Klassificering:** Verifieringslucka
- **Evidens:** Expert proxy N4 6.5s avg/18.5 skilled; Regrow84 skilled 27.6s
- **Rekommendation:** Prioritera E84 och crossed E56; Rank1 separat scope
- **Resurskostnad:** Konstantändring 0–få bytes, ingen fastställd produktändring
- **Risk:** Modellproxy, erfaren profil kan försämras
- **Implementationsplan / ägare:** MAIN/human: strata, blinded paired trials, inget pass på AI

## S05 – Normal är otillräckligt kalibrerat för nybörjare.

- **Klassificering:** Verifieringslucka
- **Evidens:** Normal N4 proxy 7.9s avg; N56 11.6s
- **Rekommendation:** N56 first comparator, N84 reserv
- **Resurskostnad:** Samma resursvillkor som S02
- **Risk:** Ej human population
- **Implementationsplan / ägare:** ROM DEV/VERIFICATION: hållbar seed/reaktionstid, nybörjarpanel

## S06 – Attacklåsning kan försvåra flykt.

- **Klassificering:** Avsiktlig mekanik
- **Evidens:** #35, GameMove, release under Swing låst
- **Rekommendation:** Analysera flyktmarginal inom lås, ändra inte
- **Resurskostnad:** 0 bytes
- **Risk:** Mjukare rörelse skulle bryta beslut
- **Implementationsplan / ägare:** VERIFICATION: press/hold/release varje fas, dörr, corner

## S07 – Rörelseblockering mellan attacker vid hållen FIRE.

- **Klassificering:** Avsiktlig mekanik, tidigare felklassad
- **Evidens:** #35 uttryckligt held FIRE totalt stilla; Cool ensam ej lås
- **Rekommendation:** Behåll exakt, inga hotfixar
- **Resurskostnad:** 0 bytes
- **Risk:** Oavsiktlig canonändring
- **Implementationsplan / ägare:** HEALTH: differential Input/PrevFire/Pos, stop vid avvikelse

## S08 – Risk för fällor vid dubbla monster, rankor och cooldown.

- **Klassificering:** Förbättring/öppen rättvisa
- **Evidens:** 630/630 valda omedelbara fatal transitions; 34/35 tidigare beam safety
- **Rekommendation:** Model reachability från tidigare state + synlighetskostnad
- **Resurskostnad:** Host-sökning ingen ROM; ev justering kräver MAIN
- **Risk:** Pruned failure ej bevis
- **Implementationsplan / ägare:** VERIFICATION: naturliga late dual, top-rank, all 18 inputs

## S09 – Dörrstängningens strategiska värde.

- **Klassificering:** Förbättring
- **Evidens:** 92 valda door/arrival fixtures säker 24f path; oracle utan door
- **Rekommendation:** Mät closures per risk/exposure, separata route jämförelser
- **Resurskostnad:** 0 implementation nu
- **Risk:** Tvingat dörrbesök strider mot fri strategi
- **Implementationsplan / ägare:** ROM DEV: parade seeds, human policy, timer invariants

## S10 – Rankornas återhämtningstid.

- **Klassificering:** Förbättring
- **Evidens:** Recovery 28 ~56 frames; 56/84 ~112/168
- **Rekommendation:** N56/E84 preliminära, 2×2 crossed comparison
- **Resurskostnad:** Konstant 1B; modesplit extra ej mätt
- **Risk:** RNG/growth service phase
- **Implementationsplan / ägare:** HEALTH: exact first growth after destroy, same RNG state

## S11 – Monstrens HP- och hastighetsfördelning.

- **Klassificering:** Skyddad parameter/analys
- **Evidens:** 6630 EnterMonster executions; HP mean1.675→2.643; caps
- **Rekommendation:** Behåll caps i första arm; jämför distributionsstrata
- **Resurskostnad:** 0 code; senare tabell/delta kräver MAIN
- **Risk:** LFSR seeds ej natural arrival distribution
- **Implementationsplan / ägare:** ROM DEV: samplingsbias, spawn state stratifiering

## S12 – Långsiktig svårighetskurva.

- **Klassificering:** Verifieringslucka
- **Evidens:** 96 60min CPU modell lanes, N4 cap limits; ej native late
- **Rekommendation:** Testa lång native replay, överlevnad censurerad
- **Resurskostnad:** Host/emulatortid; inga nya bytes
- **Risk:** Clock fixtures ≠ verklig sen session
- **Implementationsplan / ägare:** VERIFICATION: flera seed/modes/30–60min med rådata

## S13 – Stun och knockback i relation till mänsklig reaktionstid.

- **Klassificering:** Förbättring inom skydd
- **Evidens:** Stun6/knock2; LAB III delay 9–27 frames varierar
- **Rekommendation:** Mät risk mot synlighet, ingen ändring av lock/stun i första arm
- **Resurskostnad:** 0 code; senare param change separat
- **Risk:** Latency och reaktion ej konstant
- **Implementationsplan / ägare:** ROM DEV: lag perturbation, mänsklig timing, bevara hitbox

## S14 – Övergripande rättvisa och undvikbarhet.

- **Klassificering:** Verifieringslucka
- **Evidens:** 34/35 tidigare path, 1 inconclusive; ej global fairness
- **Rekommendation:** Rapportera undvikbarhet betingat på info, input och risk
- **Resurskostnad:** Host state search, inga ROM bytes
- **Risk:** Oracle privilegierad; fairness ej bevis
- **Implementationsplan / ägare:** VERIFICATION + MAIN: human playtest och failure replay

## L01 – Ljudeffekternas volymbalans.

- **Klassificering:** Förbättring
- **Evidens:** Audio PCM peak .5714 rms .1477; 0 clip; båda vol6
- **Rekommendation:** Behåll mix, testa vol4–6 isolerat, lyssningsmatch
- **Resurskostnad:** Byta immediate 1B, ev per-event table 9B; code extra okänd
- **Risk:** Digital RMS ej loudness
- **Implementationsplan / ägare:** HEALTH/GRAPHICS: level-match lyssning och TIA registertrace

## L02 – Skillnaden mellan monsterträffar och rankträffar.

- **Klassificering:** Konstaterad ljudidentitet
- **Evidens:** AttackVine och nonlethal Attack samma #0 (8,2,4,ch0)
- **Rekommendation:** Pröva redan befintlig effekt1 (4,12,6,ch0) som separat diagnostic
- **Resurskostnad:** Operandbyte 1B 0c i isolerad analogi, ej godkänd
- **Risk:** Rank kan låta för likt annat; event1 användning måste auditeras
- **Implementationsplan / ägare:** HEALTH: SFX ABX och samtidighet, ingen ändring av original

## L03 – Ljudprioritering vid samtidiga händelser.

- **Klassificering:** Förbättring
- **Evidens:** PlaySfx skriver om samma kanal; 1.80% båda aktiva i natural lane
- **Rekommendation:** Prioritet death>kill>hit>door i testmodell; inte inför utan beslut
- **Resurskostnad:** 2 priority fields naivt 2B eller bitpack; code/cykler ej mätt
- **Risk:** Missad återkoppling, timer reset
- **Implementationsplan / ägare:** HEALTH: alla par/ordningar/timer, death får ej brytas

## L04 – Repetitiva ljud under längre spelomgångar.

- **Klassificering:** Förbättring
- **Evidens:** 258 AUDC0/AUDF0 värdebyten; spectral .828 under .02 cycle/sample
- **Rekommendation:** Variera endast semantiska cues om ABX visar nytta
- **Resurskostnad:** Ev 1–9B tabell/extra RNG ej tillåten; föredra deterministisk
- **Risk:** Repetition är också viktig feedback
- **Implementationsplan / ägare:** HEALTH: long session, PCM spectrum och human rating

## L05 – Döds- och Game Over-ljud.

- **Klassificering:** Skyddad design/öppen perception
- **Evidens:** Death #5 ch1 freq sweep med Dead; GFX1 death fixtures
- **Rekommendation:** Behåll godkänt sound; test prioritet, envelope och silence reset
- **Resurskostnad:** 0 code; volume fade extra cycles om senare godkänd
- **Risk:** Klipp/avbruten signal vid reset
- **Implementationsplan / ägare:** VERIFICATION: death+door/hit, sista frame, restart

## L06 – Ljudåtergivning på riktig hårdvara.

- **Klassificering:** Verifieringslucka
- **Evidens:** Emulator PCM ej fysisk TIA/TV
- **Rekommendation:** Fysisk mätning NTSC 2 console revisions + capture
- **Resurskostnad:** Hårdvara och testtid; ingen ROM ändring
- **Risk:** Analog mix, region, display filter
- **Implementationsplan / ägare:** VERIFICATION: nivånormaliserad A/B och instrument capture

## T01 – Fullt utnyttjad synlig rasterbudget.

- **Klassificering:** Hårdvarubegränsning
- **Evidens:** GFX1 76/76; combined 75c modell 191 writes; fixed 74c
- **Rekommendation:** Byt bara mode om alla registerdeadlines + branch + actual trace passerar
- **Resurskostnad:** Ingen gratis cykel; margin 1–2 c i diagnostik
- **Risk:** Scanline overflow/pagecross
- **Implementationsplan / ägare:** HEALTH: interval/phase-specific worst-case + independent trace

## T02 – Begränsningen till två hårdvarusprites.

- **Klassificering:** Hårdvarubegränsning
- **Evidens:** 2 P sprites; NUSIZ kopior fixed offsets, M0 1/2/4/8, ball PF color
- **Rekommendation:** Pack + conditional NUSIZ; RESP1 separat vertical/horizontal test
- **Resurskostnad:** 8×256 diagnostic streams; ej dynamisk lösning
- **Risk:** Extra kopior och COLUP delning
- **Implementationsplan / ägare:** GRAPHICS: exhaustive legal spacing and conflict masks

## T03 – Avsaknad av kvalificerad hybridmultiplexer.

- **Klassificering:** Verifieringslucka
- **Evidens:** 2 fixed scene conflict kernels, 4 corpse, 2 structures; inte all-state
- **Rekommendation:** Zoner + safe fallback, inga universella påståenden
- **Resurskostnad:** Bank4 2B tail, bank0 84B; måste omstrukturera
- **Risk:** Statisk tabell ej RAM proof
- **Implementationsplan / ägare:** ROM DEV först efter GRAPHICS feasibility gate

## T04 – Ofullständig bevisning av nåbara renderingskonflikter.

- **Klassificering:** Verifieringslucka
- **Evidens:** 18000 frames en selected lane; 617 dual; 27 exact spacing; 1911 grid abstrakt
- **Rekommendation:** Nåbara renderingsstates + synthetic stress separata; state coverage
- **Resurskostnad:** Host logging offline, on-target 0
- **Risk:** Reachability och pixel visibility olika
- **Implementationsplan / ägare:** VERIFICATION: replay stratifierad, oberoende oracle

## T05 – Behov av ytterligare ROM-, RAM- och CPU-resurser.

- **Klassificering:** Hårdvarubegränsning
- **Evidens:** 117 B live/alias +11 stack; bank slack84/23/129/2; 192B stream omöjlig
- **Rekommendation:** Faslivslängd, table packing, bank-specific layout; standard F6
- **Resurskostnad:** 238 nominal bytes across four banks, inte contiguous; RAM 0 fri
- **Risk:** Stack high-water ej liveness, safe holes
- **Implementationsplan / ägare:** HEALTH: assembler map, lifetime graph, ABI och all branches

## T06 – Kerneloptimering för mer avancerad grafik.

- **Klassificering:** Förbättring
- **Evidens:** FireSampled duplicate Cool test, RR3 table slots; scheduler exact
- **Rekommendation:** Pröva redundant load/branch 5c, no behavior delta; codegen modes
- **Resurskostnad:** 4B deletion? lda zp 2B + beq2B =4B, 5c nonzero path; no proven bank layout
- **Risk:** F/Z flags, relocation branches, page crossing
- **Implementationsplan / ägare:** HEALTH: instruction/flag oracle 256 Cool×Input, native trace, recompute listing

## T07 – Ofullständig worst-case-timingbevisning.

- **Klassificering:** Verifieringslucka
- **Evidens:** DP 1026/1911 feasible bounded model; 885 counterexamples; native mature exact
- **Rekommendation:** Hybrid feasibility per scanline with all branches/page/timing; no universal WCET
- **Resurskostnad:** 76 hard constraint, 74/75 tested; no extra buffer
- **Risk:** All-state unknown; forbidden mode transitions
- **Implementationsplan / ägare:** HEALTH/VERIFICATION: exact legal mode table, fail closed fallback

## V01 – Oberoende verifiering av GFX1.

- **Klassificering:** Verifieringslucka
- **Evidens:** GFX1 previous research build/hash and 18k repeated lane, not independent authority
- **Rekommendation:** Independent rebuild and new verifier campaign
- **Resurskostnad:** Host time, 0 ROM
- **Risk:** Self-verification not independent
- **Implementationsplan / ägare:** VERIFICATION: original hash, source, full test requirements

## V02 – Omfattande naturliga gameplaytester.

- **Klassificering:** Verifieringslucka
- **Evidens:** 18k natural GFX1 + replay +432 synthetic
- **Rekommendation:** Expand random/strategy/policy/late frames and coverage, no duplication
- **Resurskostnad:** Emulator CPU/storage
- **Risk:** Large N duplicate state
- **Implementationsplan / ägare:** VERIFICATION: distinct seed/trajectory, per state coverage

## V03 – Fullständig Gopher2600-regression.

- **Klassificering:** Verifieringslucka
- **Evidens:** V1 SMOKE_PASS, Gopher CP2 regression timed-out after adds; no full pass
- **Rekommendation:** Retry isolated Gopher, deterministic digest, all states
- **Resurskostnad:** Host time, archive logs
- **Risk:** Replay emulator-specific, not physical
- **Implementationsplan / ägare:** VERIFICATION: exact toolchain, pass or fail log, compare Stella

## V04 – Långtidstest med maximalt utvecklade rankor.

- **Klassificering:** Verifieringslucka
- **Evidens:** LAB III 720 mature fixtures per cohort, no full late native
- **Rekommendation:** Natural max rank path coverage, dual+doors+corpse stress
- **Resurskostnad:** Host time/trace storage
- **Risk:** Injected length ≠ valid gameplay reachability
- **Implementationsplan / ägare:** VERIFICATION: distinct complete late plays and state witnesses

## V05 – Verkliga mänskliga speltest.

- **Klassificering:** HOLD
- **Evidens:** No actual humans; all proxy results model only
- **Rekommendation:** Blind A/B crossover, Normal novice and Expert experienced, record deaths and perception
- **Resurskostnad:** Recruitment/consent/time
- **Risk:** Practice/selection bias, no fairness guarantee
- **Implementationsplan / ägare:** MAIN only: lift HOLD after documented acceptance

## V06 – Fysisk Atari 2600-kvalificering.

- **Klassificering:** Verifieringslucka
- **Evidens:** Stella/Gopher not physical qualification
- **Rekommendation:** NTSC real console/CRT and LCD adapters, revision and capture
- **Resurskostnad:** Physical hardware required
- **Risk:** Analog color/sound/HMOVE behavior
- **Implementationsplan / ägare:** VERIFICATION: NTSC hardcopy trace/pixel/audio, report anomalies

## V07 – PAL-konvertering.

- **Klassificering:** Inte auktoriserat
- **Evidens:** Standard NTSC 262 retained
- **Rekommendation:** No PAL implementation before MAIN
- **Resurskostnad:** Not estimated; PAL 312 lines and clocks/tempo changes
- **Risk:** Canon/region and timer regressions
- **Implementationsplan / ägare:** MAIN separate authorization, frozen NTSC preserved

## V08 – PAL-specifik grafik-, ljud- och balanskontroll.

- **Klassificering:** Inte auktoriserat
- **Evidens:** No PAL candidate or measurements
- **Rekommendation:** PAL palette/50Hz timing/audio/balance separate gate
- **Resurskostnad:** Not estimated
- **Risk:** Naive rescale 60→50 changes game
- **Implementationsplan / ägare:** VERIFICATION after separate PAL implementation

## V09 – Permanent publicering av GFX1:s källkod.

- **Klassificering:** Publiceringslucka
- **Evidens:** GFX1 archive source exists and hash verified; CP1 index points raw
- **Rekommendation:** Permanent immutable source archive + hash, no product branch write
- **Resurskostnad:** Storage
- **Risk:** Incomplete GitHub actual bytes
- **Implementationsplan / ägare:** MAIN/ROM DEV: publish authorized source snapshot, readback

## V10 – Komplett permanent rådataarkivering.

- **Klassificering:** Delvis slutförd
- **Evidens:** CP1 540 files, 233492230 B verified 5 parts Drive; CP2 new artifact
- **Rekommendation:** Manifest all raw and negative runs, verify provider hash, restore test
- **Resurskostnad:** Storage and upload limit; split
- **Risk:** Links not substitute for byte check
- **Implementationsplan / ägare:** RESEARCH: publish CP2, verify part hashes and ZIP CRC

## V11 – Uppdatering av officiell canon och projektstatus.

- **Klassificering:** Inte auktoriserat
- **Evidens:** #35 corrected research classification, main unchanged
- **Rekommendation:** Provide decision proposals only, do not edit canon
- **Resurskostnad:** 0 product changes
- **Risk:** Old source and current decisions differ
- **Implementationsplan / ägare:** MAIN: separately adjudicate and version status

## V12 – Slutligt produktgodkännande.

- **Klassificering:** HOLD
- **Evidens:** No integrated candidate or independent human/hardware qualification
- **Rekommendation:** No product approval; gates required
- **Resurskostnad:** All above
- **Risk:** False PASS from diagnostics
- **Implementationsplan / ägare:** MAIN only: explicit acceptance and frozen release

## X01 – M0 formbegränsning

- **Klassificering:** Ny konkret motbevisning
- **Evidens:** M0 shape XOR1027/10596 across 648 existing states; exact 285/540 nonempty only
- **Rekommendation:** No universal M0 substitution with single contiguous width
- **Resurskostnad:** Model 1/2/4/8 widths and ≤7 shifts; exact impossible at 3px row
- **Risk:** M0 also yellow due COLUP0
- **Implementationsplan / ägare:** GRAPHICS: partial use only after exact color/pixel proof

## X02 – NUSIZ täckning i naturlig lane

- **Klassificering:** Ny begränsning
- **Evidens:** 27/617 exact copy spacing, 6/112 triple; zero Y-disjoint
- **Rekommendation:** NUSIZ payoff likely low in observed lane; don't pay fixed full cost
- **Resurskostnad:** Conditional classifier and fallback costs unknown
- **Risk:** One lane not population
- **Implementationsplan / ägare:** HEALTH: independent natural dual coverage and energy-cost tradeoff

## X03 – M0 positionsoracle

- **Klassificering:** Ny positionsavvikelse
- **Evidens:** CONFLICT0 M0 model XOR62, CONFLICT1 0; P1 unaffected
- **Rekommendation:** Measure HMOVE transfer and NUSIZ0 timing per x; isolate control
- **Resurskostnad:** Need new schedules, not free
- **Risk:** Late enable/deadline and shared priority
- **Implementationsplan / ägare:** GRAPHICS: sweep all x+width, output mask not source assumption

## X04 – Statiska tabellers resurskostnad

- **Klassificering:** Ny risk om statiska tabeller
- **Evidens:** 8×256 B static table layout vs F6 bank tail 2–129 B; RAM117+11
- **Rekommendation:** Generate run-length row classes only if proven max dynamic decode and bank fit
- **Resurskostnad:** ≥1536 B naïve row values +512 alignment, no such free bank
- **Risk:** Static 4K PoC cannot be directly integrated
- **Implementationsplan / ägare:** HEALTH: exact liveness and compressed decoder worst-case

