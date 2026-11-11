# THE CABIN — MAIN X / T2C CPU- och cachekoherensgrind

**Datum 2026-11-11. Status: PARTIAL / INCONCLUSIVE. ENDAST ANALYS.**
Ingen ny 6502-rutin har assemblerats eller profilerats för nya representationen; inga ändringar av spelkod, ROM, main, mapper, regler, promotion eller T3–T5.

## Versionerade källor
- [T2-handoff](https://github.com/Odourman/The-Cabin-Atari2600/blob/a1516e76fd8ea60f5164636b0d69aa11429360ac/docs/analysis/t2-20261111/HANDOFF_MAIN_X_T2.md), commit `a1516e76fd8ea60f5164636b0d69aa11429360ac`.
- T1 `9523f98e2daec6708194f5776cb866d84db1ead1`; T1B `06efcce65f5f665b5c4df3ce37ee93f6fa6a195b`.
- F6 originalkod `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`.
- [PoC #12 – originalrapport med faktisk tidigare 6502-probe](https://github.com/Odourman/The-Cabin-Atari2600/blob/54a5f090a50b8eab7adfb1261380c18e5ea0cc0d/experiments/alpha1-two-monsters/evidence/mainviii-poc1/REPORT.md).
- [Fullt T2C-bevispaket på Google Drive](https://drive.google.com/file/d/15YOjDI88kymFGZWtUBA0nytLdUZSlOyv/view?usp=drivesdk): 21 641 byte; **lokal** ZIP SHA-256 `7c3b3fcdb9e4eac306f6b63a09a0ed06c70edbb04f2aa4f28223338119e111dd`. Drive metadata och storlek återlästa; bytehash efter upload ej separat verifierad. Paketet innehåller full rapport, analyskod, JSON, stdout, SHA256SUMS och tidigare T2-hostförsök.

## Verkliga 6502-mätningar — äldre, inte ny kandidat
PoC #12 CPU-fixtur: upprepad RetractStep för 13 celler `8829/9395` cykler övre/nedre; tidigare direktkapnings-P2 `3680/3625` cykler för suffix 13, `1992/1986` för 7, `630/624` för 1. Hela P2-VineLogic vid lång root-cut `4493/4509` cykler. Befintlig VBlankTimer31 är 31×64=**1984 cyklers timerkvantum**; dessa hela VineLogic-mätningar överskrider denna med 2509–2525 cykler. P2:s stale `GirlBlock` efter kapning var också faktiskt observerad. P2 = BLOCKED. **Inga nya 6502-siffror tillskrivs packad T2-rankkodning.**

## Ny T2C-hostmätsiffra, konstruktiva G1-vittnen
Fristående `t2_cut_workload_probe.py` läste den tidigare T2-hostmodellens längsta G1-godkända observerade väg bland 100 körningar per kartmodell. Den kontrollerade förlustfri codec, exakt prefix, oförändrad andra ranka och före/efter union/ägarskapsbitmap vid varje möjlig träffcell.

| Uppgift | Hybrid4x8 H12/V16 | Uniform4x4 H12/V16 |
|---|---:|---:|
| Celler, rankor | 26 + 36 = 62 | 54 + 35 = 89 |
| Packade 2-bitars riktningsbytes | 16 | 23 |
| Kapningspunkter provade | 62 | 89 |
| Största kapade suffix | 36 celler | 54 celler |
| Högsta ändrade bytes i unionbitmap | 15 | 31 |
| Högsta ändrade bytes i ägarbitmap | 20 | 36 |
| Längsta root→träff-indexsökning i träffad ranka | 36 | 54 |
| Om ägare okänd: sammanlagda path-celler att pröva | 62 | 89 |

**151 avgränsade hostsnitt passerade.** Dessa är *observerade* G1-förlopp, INTE bevisade maxlängder, ROM-timers eller 6502-cykler. H12/V16 och båda kartorna är preliminära analysparametrar.

## Konsekvens för samma-bildruta-kapning
Att förkorta en redan indexerad packad väg kan vara O(1) för **logisk längd**; det räcker **inte** för tidskravet när spelet också behöver:
1. Hitta träffcellens index/ägare i lagringen;
2. Rensa eller konsekvent åsidosätta tidigare upptagna suffixceller i raster/occupancy;
3. Uppdatera rankspets, capture/grace samt alla kollisionsmasker;
4. Publicera alla ändringar före render och nästa rörelsebeslut.

**Källordningsrisk:** I befintlig `vines.inc` beräknas `GirlBlock` och `MonsterBlock` före `AxeCutCheck` och retraktion i `VineLoop`. Tidigare PoC #12 visar konkret stale `GirlBlock` efter lång kapning. En ny kandidats verkliga CPU-budget måste inkludera ny ordningsläggning eller omräkning.

## Nästa avgränsade T2-grind
För att kunna hävda T2-complete krävs isolerad **assemblerad 6502-mikrobenchmark** för: träffindex, längd/prefixtrunkering, synchroniserade occupancy/rastercacher, omberäknade GirlBlock/MonsterBlock, två rankhändelser och värsta G1-lagliga banor. Mät cykler, RAM inklusive stack och bankutrymme. F6 först; F6SC endast villkorad kalkyl, ingen mapperändring. Ingen full ROM-implementering inom detta scope.

**STOPP:** T2 fortsatt **INCONCLUSIVE**. Ingen Codex-körning startades, inga T3–T5, ingen Verification-PASS.
