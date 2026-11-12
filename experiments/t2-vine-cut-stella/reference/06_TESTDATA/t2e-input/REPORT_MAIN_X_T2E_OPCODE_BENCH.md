# THE CABIN – MAIN X / T2E: 6502-opkodmodell av en bitkartebaserad kapning

**Datum:** 2026-11-11. **Resultat: FAIL för just den analyserade root→tip-scan-algoritmen under tidigare VBLANK-timerkvantum, INCONCLUSIVE för T2 och spelets genomförbarhet.**

**Scope:** Analys enbart. Ingen ändring av spel-ROM eller officiell källkod, ingen DASM-assemblering, ingen py65-körning, inget Stella/hårdvaruprov, ingen promotion, ingen T3–T5. Detta arbete påstår inte ett oberoende Verification-PASS.

## 1. Källor och avgränsning

- T2-order: commit `a1516e76fd8ea60f5164636b0d69aa11429360ac`, `docs/analysis/t2-20261111/HANDOFF_MAIN_X_T2.md`.
- T1/T1B villkorliga geometri: `9523f98e2daec6708194f5776cb866d84db1ead1` respektive `06efcce65f5f665b5c4df3ce37ee93f6fa6a195b`.
- T2D bitmap-only: commit `27cf21ace424b694ffb83e5bf5fc115c6aff2a06`, [GitHub-rapport](https://github.com/Odourman/The-Cabin-Atari2600/blob/27cf21ace424b694ffb83e5bf5fc115c6aff2a06/docs/analysis/t2-20261111/MAIN_X_T2D_BITMAP_ONLY_2026-11-11.md).
- Ursprungligt F6-kodankare: `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`; relevant `src/edge.asm`, `src/vines.inc` och incheckad `build/bank2.sym`. Ej ombyggda här.
- 6502-instruktionernas grundcykler och straff för tagna hopp/sidöverskridande indexed read jämfördes mot publika MOS 6502-instruktionsreferenser, t.ex. https://asm198x.github.io/reference/instructions/mos6502/ och https://acwright.github.io/6502-DOCS/assembly/instructions . Det är instruktionsreferens, inte spelkälla.

### Faktisk miljökontroll

- `python3 --version`: 3.13.5 fungerade.
- `dasm`, `stella`, `ca65`, `64tass`: inte på PATH.
- `import py65`: `ModuleNotFoundError`.
- Försök att installera py65 misslyckades eftersom nät-DNS till paketindex saknades.
- Därför användes en **egen begränsad Pythonbaserad 6502-instruktionsinterpreter** för exakt de opkoder som modellen genererade. Den har inte korsverifierats mot en oberoende 6502-emulator.

## 2. Exakt avgränsad kapningsrutin

Den preliminära **hybrid4x8 H=12/V=16-kartan** har 184 tillåtna bitpositioner, 23 bytes unionbitmap. Detta är **inte fastställd canon**.

Provet genererar 165 bytes riktiga 6502-opkoder vid modelladress `$F000` med 4 ROM-tabeller över grannar (4 × 184 byte) samt två ROM-tabeller för byteindex/bitmask (2 × 184 byte), totalt **1 104 bytes tabeller**. Sammanlagt 1 269 bytes rutinkod och hjälptabeller; inga byten för integration, övrig grafik eller spelkod. Tabellerna är sidjusterade i modellen `$F100`–`$F600`.

Scratch i provet finns på RIOT-mappade `$80..$84` (fem bytes) och **den enda bitkartan** på `$90..$A6` (23 bytes). Ingen sådan RAM-allokering har godkänts i hela spelet. Programmet förutsätter redan känt **rätt rankrot och existerande träffcell**: det behöver alltså inte mäta det extra arbetet för att finna rätt ranka eller själva yxkollisionen. Det testar inte heller GirlBlock/MonsterBlock, spets-/grace-timers, renderer, TIA och riktiga bankbyten.

Från roten kontrollerar programmet fyra kardinalgrannar för varje cell med de sex ROM-tabellerna och unionsbitmapen, hittar nästa cell och går vidare. När träffcellen nås, töms varje bit till slutspetsen. Nästa granne bestäms **före** att den nuvarande cellen rensas. Ingen mellanliggande delkarta får läsas utifrån i hosttestet. Varje avkapad bitmap jämförs med den separata ordnade Pythonreferensvägen.

Det är en **avsiktligt enkel och tabelltung algoritm**, inte ett anspråk på optimerad implementation. Emulatorn räknar opkoders grundcykler och tillägg för tagna grenar/sidöverskridande; den ignorerar faktisk TIA/RIOT-timing, bankningshändelser och riktiga stack-/interruptbiverkningar. Modellen stannar på `BRK` och räknar dess publicerade 7 cykler, men utför inte interruptvektorn. Den är därför inte en riktig Atari-rasterkörning.

## 3. Resultat – faktiskt körda modelltester

Testvägarna kommer deterministiskt från oförändrad T2D-hostkod och godkänd preliminär G1-geometri. Den längsta tidigare observerade hybridvägen i de 32 långa exemplen innehåller **49 + 18 = 67 celler**. Testa varje träffcell separat; läs tillbaka efteråt och jämför mot explicit ordnad referens (ingen ägar- eller riktningsbitmap). Dessutom testades varje träffcell i T1:s positiva **30-cellsfixtur**.

| Testfall, hybrid4x8 | Modellcykler | Jämförelse 1 984 timerkvantum |
|---|---:|---|
| 49-cellsväg, klipp vid rot | **8 361** | Överskrider |
| 49-cellsväg, klipp endast spets | **7 305** | Överskrider |
| 18-cellsväg, klipp vid rot | **2 994** | Överskrider |
| 18-cellsväg, klipp endast spets | **2 620** | Överskrider |
| T1:s 30-cellsfixtur, högsta cykler för ett klipp | **2 577** | Överskrider |

**97 av 97** modellerade snitt gav exakt förväntad bitmap, men **67 av 67** långvittnets snitt och **30 av 30** T1-fixturens snitt överskred 1 984 cykler i denna specifika algoritm. Långvittnets minimum var 2 620 och maximum 8 361 cykler. 165 maskinkodsbytes SHA-256: `2d35e9b95fecd04eec70bf670b45157fe8725b98a017f2a91fc3c91c7b94634b` (återgenereras, maskinkod distribueras inte som ROM). 97 korrekta resultat är **endast en modellkontroll**, inte oberoende ROM-verifiering.

`VBlankTimer=31` i befintlig F6-bas betyder **31 × 64 = 1 984 timercykler som referens**, inte garanterad full tillgänglig beräkningsbudget. Vanlig VBLANK, overscan och faktisk frameordning är inte inkluderade. Överskridandet gäller därför den tidigare timergrinden, **inte bevis för att ingen omplanerad motor eller annan algoritm kan fungera**.

### Ytterligare praktisk begränsning

Provet kräver **1 269 byte kod + ROM-tabeller** före integration. Den incheckade `build/bank2.sym` vid den tekniska F6-commiten rapporterar `CodeEnd=$FD98`, dvs. endast `$FF80-$FD98 = 488` bytes till stubområdet. Detta är en **historisk byggsymbolfil som kan vara stale i förhållande till vissa källor** och är inget definitivt bevis om ett nytt ombygge. Det visar varför det inte är rimligt att lägga till det nya provet oförändrat utan omstrukturering av bankens befintliga kod/tabeller.

Det alternativa uniform4x4-testet har 348 tillåtna cellpositioner, så en enkel 8-bitars cellindexering med ett Y-register räcker inte; extra bank/indexlogik behövs. Därför utfördes **inte** samma opkodmodell med uniform4x4 – man får inte jämföra den direkt mot hybridcyklerna.

## 4. Status och nästa tekniska prioritet

- **PASS (mycket begränsat):** De 97 modellerade opkodskörningarna gav korrekt suffixbitmap i de givna G1-testvägarna. Opkodsmodellen har internt kontrollerad cykelbokföring mot sin egen cykeltabell.
- **FAIL för algoritmen:** En okomplicerad root→tip-vandring med fyra grannfrågor per cell ryms inte inom 1 984-cykeltimern i de 97 testade fallen.
- **INCONCLUSIVE:** Oberoende 6502-verifiering, faktisk G1-worst-case, hela F6 RAM/ROM/bankplan, GirlBlock/MonsterBlock och rendering efter klipp, två samtidiga händelser, riktig frame-/Stella-timing.

**Rekommendation:** Undvik att använda denna naiva root→tip-scan som endgame-lösning. Nästa T2-arbete bör jämföra minst en **indexerad eller inkrementellt cachad algoritm** med en packad väg, mäta isolerad maskinkod med **DASM + py65/Stella eller annat oberoende 6502-verktyg**, och inkludera collision/rasteruppdatering i CPU-budgeten. Den 23-byte bitkartan är fortsatt en intressant lagringskandidat men RAM-besparing ger inte i sig snabb same-frame-kapning. Ingen maxranklängd, 4×8-grid eller H12/V16 har upphöjts till spelregel.

**STOPP – T2 analys fortfarande öppen, T3–T5 får inte starta.**
