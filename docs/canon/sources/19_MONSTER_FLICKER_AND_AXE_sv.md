# THE CABIN – MAIN II | Beslut 19: monsterflimmer och kort yxvisning

**Datum:** 2026-11-05
**Beslutsägare:** Användaren, återgivet och avgränsat av MAIN II.
**Status:** GÄLLANDE VISUELLT PRIORITERINGSFÖRTYDLIGANDE.
**Relation:** Kompletterar beslut 17 och 18. Master Spec v1.1 gäller oförändrat för attacklogik, yxans form, attackriktningar och träffområde.

## Användarens uttryckliga förtydligande

> "Det är ok om monstren flimrar lite, tillexempel. Det brukar vara så på NES också. Yxan är så snabb också, man behöver knappt hinna se den."

## Bindande tolkning för framtida grafikarbete

1. **Monster:** Litet, tydligt märkbart flimmer är acceptabelt och medför inte automatiskt FAIL. Sträva efter så lite störande flimmer som praktiskt möjligt enligt beslut 18; tillåt flimmermultiplexering när det frigör nödvändiga TIA-resurser. Att användaren jämför med NES är en erfarenhetsreferens, inte en specificerad frekvens, pixelnorm eller direkt teknisk likhet mellan hårdvarorna.
2. **Yxa:** Yxans synliga hugg är av sin natur mycket kort. Grafikbudget behöver inte läggas på en lång, kontinuerlig visning av yxan mellan hugg. Vid själva hugget ska man ändå kunna känna igen en liten pixelyxa med skaft och bredare huvud, i fyra riktningar, i linje med Master Spec v1.1.
3. **Tidsdelning:** Yxan får vara en prioriterat kortvarig grafikhändelse när objekt samtidigt konkurrerar om P0/P1/M0/M1. Testa korta visuella exponeringar och utvärdera på rörlig skärm; ingen bestämd bildrutefrekvens eller attacktid beslutas här.
4. **Spelregler separata från grafik:** Monster fortsätter att existera och kollidera när de inte renderas på en viss bildruta. Ett hugg ska registreras enligt Master Spec v1.1 även om dess grafiska yxform bara visas kort. Synlig attackriktning och faktisk räckvidd får inte motsäga varandra; attacker får inte osynligt få orimlig extra räckvidd.
5. **Stabil flicka och läsbara hot:** Flickan ska fortsatt vara lätt att följa, och den ljusgröna fångande rankspetsen ska fortsatt vara läsbar. Prioritera inte en längre yxanimation om den får flickan att försvinna eller skymmer faror.
6. **Test och avvägning:** Jämför flera tillåtna metoder för tidsdelning i verkliga bildsekvenser. Ett visst flimmer eller en viss kort yxexponering blir inte i sig PASS; helhetsbild, läsbarhet och korrekt spelmekanik är avgörande.

## Vad detta **inte** beslutar

- Ingen exakt varaktighet för yxvisning, animation, attackintervall, cooldown, återkommande hugg eller collision window.
- Ingen ändring i regeln om omedelbart första hugg, auto-repeat vid hållen eld, neutral/riktad attack, monsterprioritet eller tre separata knapptryckningar vid fångst.
- Ingen dispens från yxans fyrvägsform och tydliga relation till träffområde; ingen rätt att helt ta bort yxans visualisering.
- Ingen ny ROM, PoC, Steg 3 eller cartridge-arkitektur auktoriseras av detta dokument.

## Statusgräns vid beslutet

Enligt senast arkiverade status 16 är PoC 2A oberoende verifierad inom statiskt scope. PoC 2B har utvecklar-PASS men väntar på oberoende verifiering; O01 och den fullständiga kombinerade kernelns resurser kvarstår öppna.

**Gäller endast framtida visuell prioritering.**
