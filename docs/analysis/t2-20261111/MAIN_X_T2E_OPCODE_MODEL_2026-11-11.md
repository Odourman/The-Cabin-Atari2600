# THE CABIN — MAIN X / T2E opkodcykelmodell (2026-11-11)

**Status: FAIL för en specifik, ännu ej optimerad root-to-tip-algoritm jämförd med gamla 31×64=1984-cykeltimern. Hela T2 är INCONCLUSIVE. Analys enbart.**

## Versionerade källor och artefakter
- Original F6 kodanker: d6bfb7c40a8bd0d11a538ad31a6934a3c770da38.
- T1: 9523f98e2daec6708194f5776cb866d84db1ead1; T1B: 06efcce65f5f665b5c4df3ce37ee93f6fa6a195b.
- T2D: 27cf21ace424b694ffb83e5bf5fc115c6aff2a06.
- Fullt reproducerbart ZIP på Drive: https://drive.google.com/file/d/1EUfH7YgwoMJJHR6edhYU3q1mvvDYsKSh/view?usp=drivesdk
- Uppladdad ZIP: 17521 byte; lokal SHA256 e495d61daac59c1e96e123348a37d613fd600f20b45391df3f6f0e09b475e928. Drive-metadata återlästa; bytehash efter uppladdning ej separat verifierad.
- ZIP: rapport, t2e_opcode_model.py, oförändrad T2D-hostkodkopia, opcode-listing, JSON-resultat, reproduktionsinstruktion, SHA256SUMS. Ren uppackning, lokal omkörning och manifesthashar PASS.

## Ny testad prototyp, begränsningar
Riktig 6502-opkodsekvens, 165 bytes med SHA256 2d35e9b95fecd04eec70bf670b45157fe8725b98a017f2a91fc3c91c7b94634b. Fyra sidjusterade grannlistor och två byteindex-/masktabeller ger 1104 ROM-tabellbyte. Programmet antog redan känd rankrot och känd träffcell, följde G1-kedjan från rot och rensade bitar från träff till spets. Preliminär hybrid4x8 H=12/V=16: 184 tillåtna celler, 23 bitmapbyte. Modell-RIOT scratch $80..$84, bitmap $90..$A6; ingen legitim integration eller spel-RAM-budget är påstådd.
97 snitt kontrollerade mot explicit referens: 67 snitt i 49+18-cellsvittne och 30 i T1:s konstruktiva fixtur. ALLA gav exakt rätt logisk bitmap men ALLA överskred 1984 modellcykler.
- Root cut 49 celler: 8361; tip cut 49: 7305.
- Root cut 18: 2994; tip cut 18: 2620.
- 30-cellers fixtur: högst 2577 cykler. Intervallet på 67-cellsvittnet: 2620–8361.

## Vad detta INTE bevisar
Den enda CPU-köraren var en egen 6502-opcode-subset-interpreter med cykelbokföring, inte DASM, py65, Stella eller verklig konsol. DASM/stella/py65 saknas, paketinstallation blockerad av DNS. Även beräkningar av verklig NTSC, TIA, två händelser, GirlBlock/MonsterBlock, bankning, stack/interrupt och allt G1-värstafall återstår. Den äldre timergränsen 1984 är ett kvantum, inte all framtida möjlig frame-budget. Detta är INTE bevis att annan bitmapalgoritm eller standard-F6 är omöjlig.
Uniform4x4 med 348 positioner undersöktes inte i denna 8-bitars indexed-kodning. Historisk incheckad bank2.sym på F6-ankaret ger CodeEnd=$FD98, 488 byte före $FF80, men den kan vara en stale byggfil. De 1269 nya bytes kan därför inte antas få plats utan omstrukturering.

## Nästa avgränsade T2-arbete
Avvisa naiv root-to-tip scan som endgame-kapningsrutin; jämför inkrementellt indexerad/cachead kandidatlösning mot packad riktning och mät med oberoende 6502-verktyg, inklusive atomär same-frame-raster/kollision, RAM/ROM/stack och double events. Behåll H12/V16 och hybrid4x8 som preliminära analysvärden. Ingen spelkod, ROM, main, mapper, T3–T5, merge/promotion eller oberoende Verification har ändrats eller startats.

**STOPP efter denna T2E-delrapport. T2 öppen.**