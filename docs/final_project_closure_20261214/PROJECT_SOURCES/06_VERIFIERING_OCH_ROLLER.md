# THE CABIN – Verifiering och roller

**Revision 2026-12-14.** Gäller fryst HUMAN PLAYTEST VII / VVC B. Dokumentationsuppdatering, inte ROM-ändring eller produktpromotion.

## Roller och mandat
MAIN: auktoritet för scope, spelbeslut, stopp och bedömning, efter användarens beslut. ROM DEVELOPMENT: endast uttryckligen auktoriserad implementation, egna utvecklartester. GRAPHICS: visuella mål och feasibility. HEALTH: teknisk riskanalys, inte implementation. VIDEO & GAMEPLAY STRESS: kritisk forskning, inte ROM-arbete. VERIFICATION: oberoende byteidentiska byggen och relevanta egna prov; får återanvända giltig evidens med exakt ROM- och scopeankare. Användarens mänskliga speltest är separat från emulatorverifiering.

## Slutlig evidens
Oberoende VII: 2 rena byggen inklusive generator, 41 968 förändrade rutinprov utan avvikelser, 688 prefix och 1008 diagnostiska ranktillstånd, 8858 matchade frames per ROM, 4 636 922 identiska PCM-samplingar per ROM, 206 HUD/resultatprov, 150 P1-modellframes, 340 SELECT/RESET-poster, 555 190 nonhotspot ROM-läsningar och 511 F6-hotspots, max stack 7. Naturlig Expert 137 762 levande frames, 38:19; ingen ny naturlig defekt. STRESS II 1 066 573 frames inklusive replayer, 915 080 levande, 45 876 levande full rasterfångst. Ej en miljon oberoende tillstånd eller fullständig WCET. Se 07.

## Om nytt konkret fel uppstår
Lås ROM och source SHA, reproduktionsinput, frame, mode, exakta provtillstånd, loggar, listningar, TIA/RAM/stack/timer. Håll A naturliga, B kompatibla diagnostiska, C historikvillkor, D fasbrott, E absoluta brott isär. Kräv relevanta pixel- och ljudprov, samt kontroll att andra funktioner inte ändras. Fullständigt tekniskt PASS får inte utfärdas när relevant bindande budgetöverträdelse kvarstår. Inget hårdvaru-PASS utan fysisk hårdvarutest. Ingen ny implementation eller promotion utan nytt MAIN-mandat.

Officiell gemensam toolchain, se 07. Vid X11/ImageMagick-problem använd gemensamma atari2600-x11-bootstrap.sh; ingen onödig ominstallation. Actual SMOKE_PASS vid native-arbete. Dokumentation eller analys av arkiverade data kräver inte ny smoke, men påstå inte att den körts.
