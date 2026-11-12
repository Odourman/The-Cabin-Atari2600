# THE CABIN — LÄS MIG FÖRST / GEMENSAM PROJECT SOURCE

**Projekt:** Atari 2600 – The Cabin
**Ögonblicksbild:** 2026-11-04, efter oberoende verifierat Steg 2 och efter grafikkernel-förstudien och ytterligare forskning.
**Avsikt:** Gemensam kunskapsbas för MAIN, ROM DEVELOPMENT, GRAPHICS och VERIFICATION i **samma ChatGPT Project**.
**Status:** Vägvisare till källor och arbetsordning, inte ett nytt beslut om spelregler eller implementationssteg.

## Börja här varje gång

1. Ta reda på den aktuella uppgiften och vilket scope som uttryckligen har auktoriserats i MAIN.
2. För **spelregler/canon**, läs `01_CANON_MASTER_SPEC_v1_1_ORIGINAL.md`, vid behov `02_BESLUTSAUDIT_FRAGA_01_50_ORIGINAL.md` och `03_OPPNA_FRAGOR_OCH_TESTGRANSER_ORIGINAL.md`.
3. För **projektstatus**, läs `04_AKTUELL_STATUS_BESLUT_OCH_GATES.md` och kontrollera om senare leverans/verifiering/beslut finns.
4. För **teknisk design och kunskap**, läs `05_TEKNISKA_LARDOMAR_OCH_KODSPAR.md`; den är rådgivande, aldrig automatiskt en specifikation.
5. För **godkännande och test**, följ `06_VERIFIERING_TESTKRAV_OCH_ROLLER.md` och den verkliga oberoende verifieringsrapporten.
6. För **var originalfiler finns**, se `07_KALLREGISTER_DRIVE_OCH_HANTERING.md`.

## Källornas inbördes auktoritet

- **Senare uttryckliga beslut från användaren via MAIN** avgör ändrad speldesign och stegautorisering.
- **Master-spec v1.1 och dess tillhörande fullständiga audit** är dokumenterat canon för spelregler, med de öppna detaljfrågorna för sådant som ännu inte är beslutat.
- **Officiell ROM/källkod och oberoende VERIFICATION** avgör vad som faktiskt byggts och testats i varje version. En verifierad verklig ROM tar företräde framför en gammal *statusbeskrivning* i masterspecen, men ändrar inte automatiskt spelreglerna.
- **ROM DEVELOPMENT:s rapporter** redovisar utvecklarens implementation och experiment, men är inte oberoende godkännanden.
- **GRAPHICS och research** lämnar mål, argument och hypoteser, inte slutliga beslut eller testbevis.
- **Originalvideor** är visuell referens för den äldre prototypen; nyare beslut har exempelvis ljusbrunt golv trots svart golv i videorna.
- **Memory och tidigare chatsvar** kan ge vägledning, men är inte ersättare för aktuell projektkälla och dokumenterade beslut.

## Särskilt skydd mot sammanblandning

- Den ursprungliga masterspecens rad `Ingen byggd eller testad ROM ...` är en **historisk ögonblicksbild**. Den skrevs före de verifierade Steg 1- och Steg 2-leveranserna. Se statusfilen.
- Steg 2 är **statisk**: fem 4 KB NTSC-referens-ROM:ar med stuga, gröna rankor och ljusgröna spetsar; inte ett spelbart spel.
- Grafikkernel-förstudien och senare granskningar av 30 källkodsprojekt är **RESEARCH**. De godkänner inte Steg 3.
- Superchip/F8SC med extra RAM är en **möjlig hårdvaruarkitektur, inte ett beslut**.
- En oberoende verifierare ändrar inte officiell spelkod. ROM DEVELOPMENT ändrar bara kod inom auktoriserat scope. GRAPHICS äger grafiska förslag, MAIN besluten.
- Filerna i denna källuppsättning är en **daterad samling**, inte en automatiskt uppdaterad live-källa. Vid nytt uppdrag, kontrollera eventuellt nyare MAIN-beslut, Drive-leveranser och oberoende verifiering.

## Rekommendation om Project Sources

Ladda upp **de åtta numrerade `.md`-filerna 00–07 separat** till samma ChatGPT-projekts Sources. Att ladda upp endast ZIP-filen kan göra innehållet svårare att söka. Om äldre versioner av samma sammanfattningar redan ligger i Project Sources, markera tydligt vilken som är daterad och gällande; radera eller skriv inte över användarens filer utan separat beslut.

Stora källkodsarkiv, originalvideor, byggloggar och kompletta ROM-paket finns hellre i **The Cabin** på Google Drive; hämta dem när ett särskilt uppdrag kräver det.
