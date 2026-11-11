# THE CABIN – MAIN X / T2 hostdelanalys 2026-11-11

**Status: PARTIAL / INCONCLUSIVE.** Egen MAIN X hostanalys, inte Codex-körning, ingen ROM, ingen oberoende Verification.

## Evidens
- Google Drive, uppladdat och metadata-läst: https://drive.google.com/file/d/11riFq-jjCUBVSQC_VaHaz32kSPNp91Q1/view?usp=drivesdk
- ZIP 13 338 byte, lokal SHA-256: 83ed2787d370cd2ed16e926d4b9792134db921bfe29c76d41e5c00b886720bd3. Ej separat bytehash verifierad efter Drive-uppladdning.
- Full rapport, analyskod, JSON-resultat, SHA256SUMS ligger i ZIP.
- T2 arbetsorder commit a1516e76fd8ea60f5164636b0d69aa11429360ac; T1B commit 06efcce65f5f665b5c4df3ce37ee93f6fa6a195b; F6-källbas d6bfb7c40a8bd0d11a538ad31a6934a3c770da38.

## Resultat, begränsat host-scope
- Två förlustfria kodningar har prövats: packad 2-bitars riktning från fast rot och 1 byte per riktad rak körning. Ägar- och unionbitmap kräver separat ordningsinformation för säker suffixkapning.
- Varje av två preliminära T1B-kartor (hybrid4x8 och uniform4x4, H12/V16) körde 3 000 logiska transaktioner, 3 429 kommando-försök och 620/636 godkända suffixkapningar. Alla 30/28 positioner i de fixerade två-rankscenarierna klipptes i separata tester. Codec-roundtrip och cache-invalidering passerade hosttester.
- I 100 längre, G1-accepterade hosthistorier per karta observerades högst 62/89 celler sammanlagt. Dessa är INTE maxgränser. Separata 338/650-cellers kodningsormar var endast serialiseringsprover, inte G1-godkända världstillstånd.
- Konservativt räkneexempel med 90 gamla icke-bitmap-variabelbyte, 8 stackbyte och 4 längdbyte: packade riktningar över tillåtna kandidatrutor 149/190 byte; med kandidatbitmap 172/234 byte; över hela kartan med full bitmap 231/348 byte. Överstiger 128 i dessa naiva fasta upplägg men motbevisar inte standard-F6 generellt.
- Atomär suffixändring i Pythonreferensmodellen bevisar inte att gamla PF-/kollisionsdata hinner uppdateras under samma verkliga NTSC-frame. Ingen 6502-cykel- eller Stella-mätning gjord.

## Fortsatt T2-grind
Analys av nåbar worst-case-längd/ordning, bytes och exakt 6502-kostnad för hitindex, suffix, rastercache och aktuella GirlBlock/MonsterBlock; F6 först, extra RAM endast som villkorad reserv. Ingen gameplayändring, F6SC-implementation, T3–T5, PR-merge eller Verification-PASS.

**STOPP: endast denna hostdelrapport är klar.**