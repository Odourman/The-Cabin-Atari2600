# THE CABIN – HEALTH FINAL → MAIN
## Fortsatt riktad granskning av omstart, stack och ljud

**Disposition: HEALTH_PROGRESS / AUDIT_INCOMPLETE / FROZEN_VII / NO_PRODUCT_EDIT / NO_PROMOTION.** Detta är inte den ursprungligen beställda fullständiga slutrevisionen. Rekommendationen är att bevara HUMAN PLAYTEST VII oförändrad medan kvarstående granskning bedöms. Ingen ny naturlig defekt har fastställts.

## Identitet och tidigare bevis

Fryst VII / VVC B, NTSC F6, 16 384 byte, SHA-256 `9d7f3ebf9e6189a15430502c1bee07e1c202360a818edf1562fc47d281d3049d`. Den bevarade binären har hashats vid återställning och efter dessa analyser. Den tidigare godkända Actions-körningen 49404634435 med faktisk SMOKE_PASS och två byteidentiska kataloggenererande byggen återanvänds; ingen ny nativekörning eller ny observerkvalificering påstås här. Den tidigare [FORENSIC III-rapporten](https://github.com/Odourman/The-Cabin-Atari2600/blob/f664f1d1cf529f79563c5583787dbd00132f83ed/analysis/health_final_20261214/FORENSIC_III_REPORT.md) och dess fullständiga evidens återanvänds.

## Nya avgränsade kontroller

Samtliga nedanstående är nya hostbaserade tester av instruktioner ur fryst maskinkod. De använder tidigare oberoende verification-core:s begränsade 6502-CPU. Den emulerar inte TIA, RIOT-timer, verkliga busscykler eller fysisk hårdvara. Testtillstånd som konstruerats i RAM är diagnostiska och inte nödvändigtvis naturligt nåbara. Antal och tabeller är inte bevis för hela spelet.

| Kontroll | Domän och utfall | Viktig gräns |
|---|---|---|
| `InitGame` $F081 | 4 096 enskilda fall, 2 048 matchade par med två olika gamla RAM-mönster, alla 256 gamla Rand, två svårighetsbitar, två FIRE-lägen och timerbyte 0/255. Spel-RAM $80–$F4 matchade inom paren; fyra förvalda rekordbyte bevarades; InitFlag, startposition, FIRE-kant och dörrtimers uppfyllde kontrollvillkoren. | Isolerad rutin; inte alla startmönster, rekordvärden, TIA-läsningar eller hela resetsekvenser. |
| Levande modehistorik $F052–$F064 | Alla fyra giltiga modehistorikvärden × alla 256 SWCHB-byte, 1 024 fall: modeförändring satte mixed-flaggan enligt oberoende övergångsregel. | Gäller endast GameLive till ModeStable, inte döds-/resultatfas eller fysiska switchflanker. |
| Resultat/SELECT/RESET | 128 kombinationer av Dead 72/73/254/255, föregående SELECT, SELECT/RESET, FIRE och mode; 80 omstarter; förvalda rekord bevarades och hållen FIRE markerades korrekt. | Syntetisk tillståndsmatris, inte fysisk inputtiming; två fasta rekordvärdepar. |
| Resultatövergång | 16 kombinationer vid Dead 71→72, fyra modehistoriker och båda SELECT/FIRE-lägen: endast rätt rekordbank uppdaterades för icke blandade historiker, mixed-resultat sparades inte. | Bestämd sluttid och bestämda tidigare rekord; ljud-/pixelpresentation ej analyserad. |
| FIRE-kant $F3DA | Alla 256 inputbyte × PrevFire 0/1, 512 fall: endast nypress gick till Attack; hållen knapp gav inte ny attack. | Endast gate fram till Attack, inte träff, timing eller hela start-/reset-historiken. |
| Ljudtimer $F4AA | Alla 256×256 SndA/SndB för Dead 0 och 1 = 131 072 syntetiska fall; dessutom alla 256 Dead-värden för ett separat B-tillstånd. Timer och skrivvärden följde den uttryckligt angivna värdmodellen. | Inte PCM eller faktisk TIA-registermaskning, simultana spelhändelser eller naturlig nåbarhet. |
| Effektval $F478 | 9 tabellindex × 256 föregående SndA-värden = 2 304 fall; prioritet, tabellvärden och X-bevarande matchade separat specificerad tabell. | Bevisar inte att spelets händelser väljer rätt effekt eller att alla samtidiga effekter planeras korrekt. |
| Render-seam PHA/PLA | 576 syntetiska fall från bank0 $FBD8 till `ToBottom`, 39/41, fyra dörrkombinationer, tre längdkategorier per ranka och åtta initieringsmönster. Exakt en avsedd PLA och återställt SP i varje prov; 288 öppen och 288 stängd högra dörren. | Startar inuti rendering, inte hela spelet; inga TIA-/WSYNC-tider eller godtyckliga tillstånd bevisas. |

Medvetna mutationer av RAM-rensningsgränsen, modebitstestet, FIRE-grenen, ljudets prioritetsgren, ljudvolymmasken och seamens PLA upptäcktes och sparades som negativa kontrollresultat. De muterade ROM-kopiorna var enbart minne i värdskript och har aldrig ersatt produkten.

## Försiktig bank-/stackmodell

En kontextkänslig men överapproximativ hostanalys startade från de fyra möjliga ingångsbankerna vid reset och följde listade branch-, JSR-, JMP-, F6-LDA-, RTS-, PHA/PLA- och PHP/PLP-vägar. Den tidigare enkla körningen tillät motsägande grenval och upprepad seam-PHA utan motsvarande PLA, vilket gav spuriösa varningar och ingen användbar stackgräns. Det negativa modellutfallet har bevarats.

Efter att kodens BCC→BCS-par $F32D–$F32F och ORA #1→BNE $F602–$F604 begränsats, och under det **uttalade extra antagandet** att seamens PHA pareras före nästa seam-PHA eller övergång till spel, nådde modellen 6 167 abstrakta tillstånd och högst **7 stackbyte**. Inga högre tillstånd uppstod i den begränsade grafen; tre vägar förkastades just genom seam-antagandet. De 576 hostproven ovan stöder antagandet i sitt syntetiska scope men bevisar det inte för alla speltillstånd.

Resultatet är därför **en villkorlig modellgräns, inte bevisad global maximal stackanvändning**. Inga allmänna bevis finns här för indexerade/indirekta oavsiktliga hotspots, aliaserande stackskrivningar, exekvering av data, interrupts eller alla register-/flaggvillkor. Tidigare faktisk observerad max 7 byte och 2 004 granskade JSR/RTS från FORENSIC III är separat, begränsad dynamisk evidens.

## Slutsats och fortsatt risk

- Ingen ny konkret ROM-defekt och ingen välgrundad binär städning har påvisats. `KEEP AS IS` är rimlig preliminär rekommendation; inga ändringar är auktoriserade.
- Tidigare kompatibel diagnostisk VBLANK **FAIL 2629/2600** kvarstår. Naturlig timing är endast SCOPED PASS; universell WCET är UNPROVEN; fysisk Atari är NOT TESTED.
- Fullständig RAM-/registerliveness och global stack-/bussgräns, naturligt nådda sena samtidiga händelser, komplett oberoende spelmekanikmodell samt temporal grafik- och ljudevidens är ännu inte utförda i det omfattande scope användaren beställde. Det finns ingen här påvisad blockerare som gör dessa frågor uttömda.
- De ursprungliga 18 frågorna, 20 statusområdena och täckningsmatrisen finns i föregående FORENSIC III-paket. De nya isolerade resultaten ovan förbättrar endast de uttryckligen angivna deldomänerna och ändrar inte övriga begränsningar eller prioriteringar.

STOPP för denna rapportering → MAIN. Ingen produktionsfil, ROM, timer, reserv, main eller release har ändrats av dessa analyser.
