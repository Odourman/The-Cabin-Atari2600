# THE CABIN – Aktuell status och grindar

**Revision 2026-12-14.** Gäller fryst HUMAN PLAYTEST VII / VVC B. Dokumentationsuppdatering, inte ROM-ändring eller produktpromotion.

## Fryst slutkandidat
HUMAN PLAYTEST VII / VVC B, Drag2 + Monster Pressure + streckiga rankor, NTSC F6 16 384 byte.
SHA-256 `9d7f3ebf9e6189a15430502c1bee07e1c202360a818edf1562fc47d281d3049d`.
[ROM](https://drive.google.com/file/d/1vPBwiQsCQGbr8rvABikb9D6tex9Y9lon/view); [källcommit](https://github.com/Odourman/The-Cabin-Atari2600/tree/79dfc58548a4a28563ec3888e7c897d4422c3a00/development/vine_visual_consistency_gate_i); [oberoende slutverifiering](https://github.com/Odourman/The-Cabin-Atari2600/blob/4f8d2bed864e7bda8fd33b9f37e48d1097fb12aa/verification/vii_final_release/REPORT_TO_MAIN.md).
Lokalt jämförde MAIN 14 december användarens Cabin, The.bin, fryst VVC B och källarkivets hash; de båda ROM-filerna matchade exakt. Ingen ROM-ändring efter VII.

| Grind | Status |
|---|---|
| Speldesign, balans, grafik, ljud | ACCEPTED / CLOSED |
| Reproducerbarhet | Två rena native DASM-byggen inklusive katalogregenerering, PASS |
| Funktion, grafik, RAM, stack, bank | SCOPED PASS |
| HPVI→VII ljudfasekvivalens | PASS i matchat scope |
| VIDEO STRESS II | 1 066 573 naturliga frames, 915 080 levande inklusive replayer; accepterad med begränsningar |
| Naturlig timing | SCOPED PASS: VB2317/2600, OS1789/2150 |
| Kompatibel diagnostisk timing | FAIL: VB2629/2600 |
| Universell WCET | UNPROVEN |
| Fysisk hårdvara | NOT TESTED |
| Ovillkorlig releasekvalificering | NOT GRANTED |
| Produktpromotion / merge | NO AUTHORIZATION |
| ROM DEVELOPMENT | CLOSED; alla implementationsgrindar stängda |

## Bevarade referenser
TI SHA `602298c417f70cf99c2325f5feef20709be98d7b6ae71e6f8d15385542232223`; HPVI SHA `271675a25c49b6390d497525d5708a67bed436396d1695e1a44bd05ce856687f`. TI→HPVI 47 byte (bank2 16, bank3 31). HPVI→VII 391 byte i bank0 enbart render.inc. TI-reserv FD7C–FEA4, 297 byte oförändrad. Q/D/L, OPT III, R2/R3/R4, PAL och H6 är inte auktoriserade. Inga avvisade eller historiska varianter är ny bas.

MAIN:s slutbeslut: behåll fryst VII; avsluta utveckling, bevara diagnostic FAIL utan att omklassificera. Endast arkivering/dokumentation nu. Eventuella framtida buggfixar kräver nytt uttryckligt scope och oberoende verifiering; ingen automatisk promotion.
