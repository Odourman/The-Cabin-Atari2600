# THE CABIN – MAIN II | Nytt visuellt designbeslut: dörrstatus

**Besluts-ID:** MAIN-II-DOOR-VIS-2026-11-05-01  
**Datum:** 2026-11-05  
**Beslutsfattare:** MAIN II efter uttryckligt användarval i MAIN II-chatten  
**Status:** BESLUTAD VISUELL MÅLBILD / TEKNISKT OPRÖVAD  
**Förhållande till original:** Separat senare tillägg; originalfiler 00–07, Master Spec v1.1 och audit 1–50 förblir byteoförändrade.

## 1. Bakgrund och auktoritet
Master Spec v1.1 §2 anger två sidodörrar, en mitt på vänstra väggen och en mitt på högra. Båda ska visas öppna/stängda. §6–7 fastslår att monsterinträde och öppning sker samtidigt utan förvarning eller dörröppningsanimation; flickan stänger en öppen dörr automatiskt vid beröring. I §13 anges den exakta visuella gestaltningen av öppna/stängda dörrar som en tidigare öppen detalj. Användaren har nu uttryckligen accepterat MAIN II:s förslag om vertikalt respektive horisontellt brunt streck, med en tydligt fri öppning när dörren är öppen.

## 2. Beslutad visuell målbilder
- **Stängd:** Ett synligt vertikalt, mörkbrunt/brunt dörrblad eller streck blockerar visuellt respektive dörröppning.
- **Öppen:** Själva öppningen ser fri ut. Ett kort, horisontellt brunt dörrblad eller streck sträcker sig från öppningens kant in mot rummet och signalerar att dörren står uppslagen. Öppningens kontrast ska vara tydlig mot väggen; exakt bakgrundsfärg är ännu inte TIA-godkänd.
- **Symmetri:** Vänster och höger dörr följer samma teckensystem, med spegelvändning där det behövs.
- **Konsekvens:** Grafiken följer alltid respektive dörrs faktiska open/closed-speltillstånd. Båda kan vara öppna samtidigt och deras tillstånd får skilja sig åt.
- **Timing:** Växla synligt tillstånd omedelbart när spelregeln ändrar dörrens status. Ingen interpolering, rotationsanimation, förvarning eller fördröjning ska införas.
- **Läsbarhet:** Spelaren ska tydligt kunna se öppet/stängt utan att en färgskillnad ensam behöver bära informationen. Placeringen får inte vilseleda om själva dörröppningens spelmässiga funktion.

## 3. Bevarade canonregler, ingen ändring
- Flickan kan aldrig lämna stugan genom dörrarna.
- Dörrarna släpper in monster vid redan beslutade villkor. Monsterinträdet är omedelbart vid öppningen, utan särskild öppningsanimation.
- Flickan stänger en öppen dörr genom att röra vid den, ingen knapp.
- Stängning kan ske trots att dörrens monster fortfarande lever.
- Oberoende dörrtimers, monsterplatser och tillägg av väntetid vid faktisk stängning under aktiv timer påverkas inte.
- Väggarnas och dörrarnas roll som hinder ändras inte av den skissade streckorienteringen.

## 4. Teknik och visuella öppna punkter
Beslutet fastslår bara vilken statusmarkering spelaren ska se. Följande är öppet och måste analyseras innan implementation:
1. Exakt koordinat, tjocklek, längd och fästpunkt för vertikalt och horisontellt dörrblad mot den godkända stugans verkliga vägggeometri.
2. Om tillstånden kan representeras med växling av playfield-data utan extra sprites, samt hur vänster och höger sida påverkar PF-registernas timing.
3. Hur brun färg hos dörrbladet kan samexistera med ljusbrunt golv och eventuella rankor på samma rasterband.
4. Hur stängd/öppen markering förhåller sig till figurers överlapp, monsterinträde och stängningskontakt; inga nya kollisionsregler får införas tyst.
5. Om dörrens öppning ska vara mycket mörk eller bara fri i den aktuella bakgrundsfärgen; beslutet kräver tydlig formskillnad, inte en ny låst TIA-färgkod.

Illustrationer och pixelritningar är **arbetsförslag, inte ROM- eller hårdvaruverifiering**. Figma är inte en förutsättning för dessa tillgångar; original kan framställas som versionshanterade pixelmatriser.

## 5. Verifieringskrav vid framtida uttryckligt auktoriserat arbete
En senare teknisk prövning behöver visa minst: vänster/höger stängd, vänster/höger öppen, två oberoende statuskombinationer, samtidig dörröppning, monster nära öppning, automatisk stängning och bibehållen raster-/färgstabilitet. Granska synlig form, registerdeadlines, cykler, rätt spelstatus och visuell läsbarhet i faktisk visningsskala. Ingen ny ROM körs eller beställs genom detta dokument.

## 6. Projektgränser
Master Spec v1.1 gäller i övrigt oförändrat. Steg 1–2:s begränsade tidigare godkännanden påverkas inte. Kernel PoC 1.0 är fortsatt oberoende verifierad DELVIS, generell kernel olöst. **Steg 3 och Kernel PoC 2.0 är inte auktoriserade. Superchip/F8SC är inte beslutat.** Ingen officiell implementation ändras genom detta beslut.
