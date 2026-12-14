# THE CABIN – Öppna frågor och testgränser

**Revision 2026-12-14.** Gäller fryst HUMAN PLAYTEST VII / VVC B. Dokumentationsuppdatering, inte ROM-ändring eller produktpromotion.

## Endast tekniska kvarstående begränsningar
| Område | Status | Hantering |
|---|---|---|
| Intern VBLANK ≤2600 | FAIL i kompatibel diagnostik; max 2629 | Behåll negativ evidens. Naturlig nåbarhet varken bevisad eller utesluten. Ingen dispens. |
| Naturlig timing | SCOPED PASS, maxima 2317/1789 | Ingen observerad naturlig överträdelse; ingen universell WCET. |
| RIOT/raster | 262 linjer och bit7 ej satt vid första poll i kompatibla negativa prov | Nominell timer 2752; maxfall 123 cyklers nominell marginal. Inte bevis för alla tillstånd. |
| Fysisk Atari 2600 | NOT TESTED | Rekommenderad frivillig hårdvarutestning av exakt fryst ROM; dokumentera maskin och TV. |
| Sent Expert-spel | 38:19 ny obruten överlevnad, inte 60 min | Täckningsbegränsning, inte konstaterat fel. |
| Extrem simultan belastning, temporal RR3, full emulatorparitet | Ofullständigt verifierat | Ingen ny allmän kampanj utan konkret motivering. |
| Drag2 | Naturlig risksituation, 18/18 enklare suffix dödliga men original varierad input överlevde ytterligare 665 frames | Ingen bevisad permanent inlåsning; accepterad balansrisk. |
| Produktpromotion | Ej auktoriserad | Separat uttryckligt beslut behövs; ovillkorlig kvalificering ej beviljad. |

Spelbesluten är avslutade. Inga öppna designvärden eller uppdrag från november återaktiveras. Om konkret fel upptäcks, rapportera ROM-hash, inputhistorik, naturligt/diagnostiskt ursprung, reproduktionssteg, konsekvens och minsta ändringsscope till MAIN innan implementation.
