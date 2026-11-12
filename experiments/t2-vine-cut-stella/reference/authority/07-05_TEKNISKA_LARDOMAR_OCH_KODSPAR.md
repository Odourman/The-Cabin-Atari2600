# THE CABIN — TEKNISKA LÄRDOMAR OCH PRIORITERADE KODSPÅR

**Sammanställd:** 2026-11-04, efter AtariAge/handböcker, fem historiska spelkällor, en källkodssamling med 30 projekt och ett 173-URL-register.
**STATUS: RESEARCH / RÅDGIVANDE. INTE CANON, ROM-IMPLEMENTATION ELLER VERIFICATION.**
Sök upp angiven fil och kodställe i originalarkivet för full kontext innan arbete. Rapporterad kodkommentar/cykelsiffra är inte alltid oberoende ommätt.

## Hårdvaruregler att aldrig förlora ur sikte

- En bildrad ger **76 CPU-cykler** både i NTSC och PAL. Att skriva till rätt TIA-register *före pixeln* är minst lika viktigt som att räkna totalcykler.
- Ingen framebuffer. PF0 har fyra användbara bitar och PF1/PF2 vardera åtta per halva; asymmetrisk PF kräver kontrollerade skrivningar mitt i raster.
- P0/M0 delar `COLUP0`; P1/M1 delar `COLUP1`; ball/PF använder `COLUPF`. En extra ROM-bank gör inte fler player-färger.
- `WSYNC` väntar till nästa rad; `HMOVE`/`RESPx` har hårdvaruspecifika timingkrav. `CXCLR` krävs för att rensa kollisionslatchar.
- Vanlig 2600 har **128 byte RIOT-RAM**, med stack och variabler i samma lilla område. F8 bankswitching ≠ F8SC extra RAM.
- Bygg alla sanningsanspråk på den faktiska kompilerade och körda ROM-versionen; ursprungliga Atari- och TIA-guider har högre hårdvaruauktoritet än en blogg.

## De mest relevanta bevisade *kodmönstren* (ej bevisade lösningar för The Cabin)

| Prioritet | Kodkälla / exakt kodställe | Mönster och betydelse | Viktig begränsning |
|---|---|---|---|
| 1 | `keithadler/cyloid/game.asm` rader 7–32, 68–143, 716–815, 1679–1762 | P0 spelare, P1 varierande fiender, M0 projektil, PF-hinder; tvålinjerskernel och uppdelad logik. Författaren anger högst 61/71 cykler för två radtyper. | Inte ommätt; enklare hinder och fiendeflimmer. Kontaktdöd och attackrespons får inte tyst bli varannan frame. |
| 2 | `RobinSergeant/2600-Snakes/snakes.asm` rader 45–47, 89–92, 660–735, 784–863 | **Två bitar/riktning**, fyra steg/byte; separat PF-bitkarta för occupied cells. Potential för två rankornas vägminne. | Snake rör även svansen, våra rankor är förankrade, kapbara och har återväxt. README 16×16 motsäger koden 24×16. |
| 3 | `hippopotamus-prime/astar-free/kernel.asm` rader 57–75, 96–191; `map_loader.asm` 21–27, 105–189 | Asymmetriska PF1/PF2-tabeller och färdigberäknade ritdata; exakta rasterfönster. | RAM-buffertar kan bli för stora; saknade bygggenererade filer i detta arkiv; GPL, odokumenterade opkoder och valfri AtariVox. |
| 4 | `chesterbr/2048-2600/2048.asm` rader 81–108, 286–345; `graphics.asm` | Tidsstyrd P0/P1-multiplexering, överlagrat temporärt RAM, siffror/BCD. | HUD och monster kan inte samtidigt använda samma P1 utan ny planering. |
| 5 | `Earth-2/bbb-cowboy-simulator/bbb.asm` rader 103–234, 172–188; `monsters.asm` 12–79, 117–188 | Explicit monsterdata, spawnchanser och animationer, RAM-overlays för aldrig samtidiga tillstånd. | Våra två levande monster behöver **separata** samtidiga state-poster. |
| 6 | `akumanatt/2600-wordle/src/main.asm` rader 7–46, 48–104, 133–147 | RAM/stack-varning, bankbryggor och `INTIM`-styrd uppgiftsplanering. | Annan assemblerdialekt; kod inte generellt DASM-kompatibel. |
| 7 | `retroverse-studios/stellas-evolution/.../src/main.asm` rader 53–59, 304–334 | F8 med två 4 KB-banker och gemensamma trampoline-stubbar. | F8 ger ingen extra RAM; ej ombyggt inom vår analys. |
| 8 | Historiskt `Dark Chambers`: `MAZE.S`, `KERNAL.S`, `EQUATES.S` | Skapa PF-karta och separera ritning från spellogik; traditionell extra kassett-RAM är historiskt möjlig. | Inte en komplett lösning för fria rankformer, kollisionssemantik och två monster. |
| 9 | Historiskt `Crystal Castles`: `CCKRN.MAC.1` | Spriteresurs kan återanvändas vertikalt. | Två monster på samma rad fortfarande problem. |
| 10 | Historiskt `Pole Position`: `POLE26.S` kring rader 2144–2197 | Specialiserad fler-teckens-HUD; studiekandidat till `MM:SS`. | Ingen The Cabin-HUD är byggd. |
| 11 | Historiskt `Crack'ed`: `TREEKER.KER`, `PIPEKER.KER` | Särskilda ritrutiner och färgscheman per region. | Prototypkod, behandla inte som stabil lösning utan bygg/test. |

### Viktiga fristående tutorial- och kodkällor

- Atari/Steve Wright, *Stella Programmer's Guide*: TIA, RIOT, 76 cykler, PF- och färgdelning, spelkontroller. Original: `stella.pdf`, `2600_guide.pdf`.
- Andrew Davie, *Atari 2600 Programming for Newbies*, kapitel 16–18, 25: RAM overlays, PF-deadlines, asymmetri och timeslicing.
- Darrell Spice Jr., *Let's Make a Game*, steg 4–5: tvålinjers-kernel och `VDELP0/VDELP1`.
- Steven Hugg, *The Versatile Playfield Kernel* och *The Three-Stream Versatile Kernel* (2025): tabellstyrda registerhändelser; **starkt kandidatspår men begränsar hur ofta register kan ändras**.
  - https://8bitworkshop.com/docs/posts/2025/versatile-playfield-kernel.html
  - https://8bitworkshop.com/docs/posts/2025/versatile-three-stream-kernel.html
- Óscar Toledo, `nanochess/book-Atari/demo10_1.asm`: 48-pixel-sifferkernel med VDEL och explicit instruktionscykler. https://github.com/nanochess/book-Atari/blob/master/demo10_1.asm
- Stellas `src/emucore/CartF8SC.hxx`: dokumenterar F8SC = två 4K-banker + 128 byte extra kassett-RAM, separat skrivadress `$1000-$107F` och läsadress `$1080-$10FF`; inte vald officiell mapper. https://github.com/stella-emu/stella/blob/master/src/emucore/CartF8SC.hxx
- Dennis Debro, *Pacman4K* README: beskriver avsiktligt 20 Hz-objektflimmer som ROM-budgetkompromiss; **förbjuder vidare distribution av källkod**. Länka till källan, kopiera inte: https://github.com/DNSDEBRO/Pacman4K

## Hypoteser att jämföra, inte implementera utan uppdrag

**H1: Renderingspipeline över två skärmrader:** förbered nästa rads PF/färg/spritedata tidigare, eventuellt zoner och VDEL. Fördelen är mindre arbete i kritiskt raster. **Kräver bevis att pixelgränserna för ljusgrön spets fortfarande fungerar.**

**H2: Begränsad registerhändelse-streaming:** låt en snabb synlig kernel läsa redan planerade TIA-skrivningar. Kandidat från Steven Hugg. **Kräver bevis att alla nödvändiga rankböjar, vägghörn och två spetsar ryms.**

**H3: Separat vinrankevärldsmodell:** beständiga rankvägar i komprimerad form + liten ritbuffert + scratch-RAM för tillväxt/kollision. Möjlig riktning-per-steg (2 bitar), alternativt långa raka segment (riktning + längd, RLE). **RLE-beskrivningen är vår inferens, inte byggd kod från referenserna.**

**H4: Extra F8SC RAM:** prova enbart efter MAIN:s uttryckliga beslut om hårdvarukrav. RAM löser lagring, inte färg eller CPU.

**H5: Överlagringar för spetsar:** kan kringgå en PF-kant men konkurrerar om P1/M1 och kan kräva icke godkänt flimmer. **Ingen accepterad grafikkompromiss finns.**

## Gör aldrig dessa fel

- Förväxla att källkod finns med att den **kompilerats**, än mindre med att den är en **The Cabin-lösning**.
- Påstå inte att `AStar` är en bevisad A*-pathfinder; dess namn avser ett annat spel.
- Påstå inte att Superchip ökar 76-cykelgränsen, ger en andra TIA eller en ny CPU.
- Kopiera inte GPL-kod, proprietär källkod eller demos in i officiellt spel utan uttrycklig licens- och designgranskning.
- Skapa inte en oannonserad maxlängd för rankor enbart för att RAM är ändligt.
- Använd inte en grov PF-kollisionsbit som synonym för "flickan sitter fast" eller "yxan träffade monster".
- Tolka inte rapportens **4/30 lyckade testlägen** som att Atari 2600 generellt bara klarar 4/30; det gäller den prövade algoritmen och scenmängden.

## Nästa minimala tekniska beslutsunderlag (researchförslag)

En **separat auktoriserad** PoC skulle jämföra traditionell tvåskärmrads-/bandkernel med ett registerhändelse-/stream-upplägg i *samma* worst-case-scen:
- Två ljusgröna spetsar på en skärmrad, direkt intill gröna rankkroppar.
- Mörkbruna väggar och ljusbrunt golv där de faktiskt kan överlappa grafikområden.
- Simulerad P0-flicka, P1-monster och M1-fäste/färgkonflikt.
- Faktiska skrivcykler före PF-deadlines, stabil NTSC-radbudget och skärmbildsjämförelse.
- Separat RAM-proof: två kapbara, återväxande rankor i testade lägen med realistisk state-minne, ingen tyst ändring av spelregler.

Detta beskriver **vad som vore värdefullt att verifiera**, inte ett tillstånd att börja.
