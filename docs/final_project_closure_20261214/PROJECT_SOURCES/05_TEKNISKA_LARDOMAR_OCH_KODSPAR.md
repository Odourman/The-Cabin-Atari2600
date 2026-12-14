# THE CABIN – Tekniska lärdomar och kodspår

**Revision 2026-12-14.** Gäller fryst HUMAN PLAYTEST VII / VVC B. Dokumentationsuppdatering, inte ROM-ändring eller produktpromotion.

## Faktiska gränser och resurslayout
16 384 byte F6, fyra banker. 128 byte RIOT: 117 variabel-RAM, 11 reserverad stack, max observerat 7 i slutverifiering. 36 Mix-byte, 27 förberedelserader. 262 totala NTSC-linjer, 192 synliga, 76 CPU-cykler/linje, 14 592 synliga cykler i riktade bussprov. VBLANK 2600, Overscan 2150 bindande. Nominell RIOT VBLANK 43×64=2752. TIA-pixeldeadline kan vara tidigare än WSYNC; cykelbudget ensam garanterar inte korrekt pixel.

## Bevarade tekniska resultat
- TI:s T/I-komprimering av kollisionsdata, bank3 FBFF–FFFF oförändrat efter TI. 297 EA-byte FD7C–FEA4 reserverade; bortkastade wrong-page-läsningar FEF3→FE15 observerade. Inte bevis för godtycklig användning. Bankslutsutfyllnad och alignment är potentiell plats, inte automatiskt ledig funktionell kod. Ingen ny allokering.
- Drag2: gcd för fraktionssteg 1, tidigare jämnhetsinvariant ogiltig. Invariantanalys måste använda ny födelsekadens och faktisk historik; B-kompatibilitet betyder inte nåbarhet. Klass C villkorlig historikkonflikt, D faskonflikt, E absolut invariantbrott. Undvik godtycklig RAM-randomisering.
- VVC B: MidEven wall-only, MidOdd rankmask; root-even och last-even lämnar rank tom, M1-bryggor bevarade. Samma P0/P1, 128 RAM och PCM i matchade prov. A krävde faslokal cache och hade tidigare raster- och spriteguard-regressioner; inte vald. R2/R3/R4 låsta.
- HEALTH rapporterade 20 överlappande negativa mätpunkter, exakt host-reproduktion av tidigare cykeltal (11 B, 2 C, 7 D). Sista relevanta WSYNC avslutas vid 2345; därefter 275–284 cyklers arbete. 2629 överskrider intern budget med 29, nominell RIOT-marginal 123. Timerflagga vid första poll noll och 262 rasterlinjer i analyserade fall. Detta är inte globalt fysiskt deadlinebevis.
- HEALTH:s teoretiska reserv: direkt MonsterPtr utan redundant Ptr-kopiering −12 cykler; separata HUD-siffertabeller −20 cykler, +100 ROM-byte, föreslagen alignment F96E–F9FF. Totalt −32, beräknat 2597 i värsta kompatibla fall (3 cyklers intern marginal). Inte implementerat eller kvalificerat; skydda registerliveness, RAM-alias, spritepekare och TIA-latchar. Ingen anledning att införa nu.
- Separat kvalificera nya hostinstrument. Lean Stella verifierad för RAM/polls/raster, inte full buss/stack/pixlar/PCM. Faktiska native prov och hostmodell redovisas åtskilda. Ny native-körning kräver aktuell godkänd gemensam toolchain och faktisk SMOKE_PASS. Tredjepartskod kräver licensgranskning.
