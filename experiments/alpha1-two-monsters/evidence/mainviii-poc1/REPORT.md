# MAIN VIII uppdrag #12 — utvecklarresultat: BLOCKED

2026-11-11. Isolerad genomförbarhets-PoC 1. Ingen oberoende Verification II-PASS, merge, promotion eller officiell ROM.

## Identifiering och källor

Arbetsgren: `experiment/mainviii-f650-instantcut-feasibility-20261111`.
Start-HEAD `5c7ed915ed2d44d6736e2e65a02c3ef6cb6cdcfc` verifierades mot GitHub; förälder `62375c84e6ea4d8afe3cf1fac73201e4a79dbf11`. Officiell main var `d960f90e19856afa6fabea21fd90f397ac63194d`. Originalet byggdes från `d6bfb7c40a8bd0d11a538ad31a6934a3c770da38`. Ingen extra fjärrgren skapades.

Den fullständiga användartexten och Git-arbetsordern anger tillåtet scope inklusive senare rank- och monsterstartregler. AGENTS.md, angivna README/build/src-filer, inkluderade assemblerfiler och föreskrivet workflow/CPU-test granskades. Drive-läs-/uppladdningsverktyg exponeras inte i sessionen; Drive-originalen har inte öppnats. Det är ingen kvarstående uppdragskällblockerare eftersom hela den operativa ordern tillhandahölls i chatten.

Miljön återhämtades från tidigare felstatus; verkliga kommandon och byggen kördes. Ursprungliga lokala ospårade raster_plan.json för Steg 3A/3B fanns redan och lämnades orörda. Frysta baslinjer, main och historiska experimentgrenar ändrades inte. Det gamla MAIN VII-workflowets push-filter matchar inte denna gren; det lämnades oförändrat. Alla redovisade tester kördes lokalt, ingen ny Actions-körning påstås.

## P0 — reproduktion: PASS inom angivet scope

DASM 2.20.14.1, Python 3.12.14, Pillow 12.3.0, py65 1.2.0. `sh experiments/alpha1-two-monsters/build.sh` med dessa verktyg gav exakt 16384 byte i fyra 4096-byte-banker.

| Variant | ROM SHA-256 | F650 i native Stella |
| --- | --- | ---: |
| Original | 23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5 | 268 |
| Oförändrad HStrip | 9fbabc43bacc35f0383e41559eb9cc39010bbcfdcb90fae7ebb9bffbbd0b84f0 | 264 |
| P1 maskoptimering | 20977d36635c36b048e4f32221390bcb24e36ef8d10e6ebeb2e7a182278e673c | 262 |
| Slutlig P2 feasibility-kandidat | c4379a7b687cbda1bf30494454e9c242e624e48c9d96516a9676d8fb0b2a79c9 | 262 |

Original och HStrip matchar de föreskrivna hashvärdena. De separata P1- och HStrip-snapshotsen byggdes om ytterligare en gång och ROM jämfördes byte för byte.

Stella 6.7.1 byggdes från officiell commit `bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94`, med exakt de tre Pachinko-patchskripten från `9ed8184e868c50c8469a8f6f4fd419e63714a292`. Native X11/Xvfb användes, inte den gamla SDL dummy-körningen. PACHINKO_CASE=POP_AGGRESSIVE, SEED=2026111007, DIAG_BOOT_RAND=180, STOP_FRAME=700 och TRACE_PC=1. Kontrollvarianten satte dessutom DIAG_SKIP_FIRE=1 enligt den bevarade patchen. Inga ytterligare ROM-/RAM-patchar lades till i Stella.

Alla sex replays lämnade 700 FRAME- och POP-poster. Original kontra HStrip har 0 världsmismatch över 700 rutor när rasterradantalet undantas. Originalets kontroll utan tredje FIRE har F650=262, men även ett senare överskridande vid F658=267; kontrollen får därför inte beskrivas som helt timinggodkänd. P1-kontrollen hade 262 rader för samtliga rapporterade rutor 2–700.

## P1 — F650 tidsdelmål PASS, sammanhållen ekvivalens FAIL

VStrip cachelagrar kolumnens byteindex/mask en gång för de tre radproberna. Alla 39240 ursprungliga CPU-differensfall passerade mot originalets faktiska assemblerade bank 2: returvärde, X och V0/V1. Samma test kördes även på slutlig P2-bank. Det är utvecklartester, inte oberoende PASS.

Native PC-tidsstämplarna är mätta mellan VineLogic och ToB0Vines. Viktigt: PC-loggens löpande frame-counter 649 innehåller uppdateringen som producerar den färdigrapporterade F650-rutan. Det är inte samma etikett som den presenterade FRAME-posten. Råfilerna har inte ändrats för att flytta nummer.

| Variant | VineLogic vid PC-counter 649, CPU-cykler | Slutrapportens F650 |
| --- | ---: | ---: |
| Original | 2370 | 268 rader |
| HStrip | 2104 | 264 rader |
| P1 | 1951 | 262 rader |
| Slutlig P2 | 1837 | 262 rader |

Trots uppnådd 262-raders F650 har **P1 fem världsmismatch** vid rutor 86 och 299–302. Rand och TipRow0 skiljer sig: vid F86 är ursprunglig TipRow0=$FF och kandidatens 0; vid F299–302 är ursprunglig TipRow0=0 och kandidatens 1. Snabbare maskarbete ger tidigare tillväxt genom den befintliga timergrinden. Detta är en oavsiktlig världsändring enligt P1:s krav, och har inte dolts, tolererats bort eller kallats ekvivalens-PASS.

Ingen `cmp #6` höjdes för att skjuta upp kapning. Alla maskgeometrier behåller nuvarande två separata femradersområden.

## P2 — två prövade varianter, blockerande budget och stale-mask-fel

### Variant 1: genomför hela befintliga retraktionen i samma uppdatering

En CPU-driver anropar den verkligt assemblerade RetractStep upprepade gånger tills CutCell=$FF. Detta är en faktisk 6502-instruktionskörning med syntetiskt initialiserad RAM-fixtur, inte en Python-implementation av kapningsalgoritmen.

För en 13-cellers vinklad ranka tar fullständigt suffix 8829 cykler för övre rankan och 9395 för nedre. Prefixresultatet i de sex testfallen är korrekt. Tidsbudgeten är otillräcklig. Denna variant infördes inte som en fungerande runtime-lösning.

### Variant 2: förälder-först-vandring i befintlig ägarregion

Slutkandidaten clearar cellens bitmapbyte direkt, provar först riktningen bakåt och följer återstående grannar mot roten. Ett anrop fullföljer suffixet; timergrinden och två-celler-per-frame-trunkeringen har tagits bort från cut-vägen. Ingen kort maxlängd infördes och inga nya RAM-byte reserverades.

För att rymma försöket återanvänds V2 för HStrip-X i stället för PHA/PLA och ColOfX-tabellen slutar vid x139. Detta är en tabellbudgetändring inom nuvarande koordinatdomän: normal aktorkollision når högst x132, sista yxsample högst x139. Det är inte en ny spelplansgräns. Framtida större koordinatdomän kräver ny granskning.

| Ranka | Suffix 13 celler | Suffix 7 celler | Suffix 1 cell |
| --- | ---: | ---: | ---: |
| Övre | 3680 cykler | 1992 | 630 |
| Nedre | 3625 cykler | 1986 | 624 |

I dessa sex fall försvinner träffcellen och hela suffixet i ett anrop, prefixet bevaras och den andra rankans bitmaprot lämnas orörd. Varje steg i den långa vägen godkänns av **den befintliga assemblerade Clearance-rutinen**. Det är alltså inte ett motexempel som endast fyller hela kartan med olagliga celler.

Exakt lång övre väg: (8,0),(8,1),(8,2),(8,3),(8,4),(7,4),(6,4),(5,4),(4,4),(3,4),(2,4),(1,4),(0,4). Nedre speglas till rader 9..5. Cut vid (8,0) respektive (8,9). Den andra rankans rot är samtidigt satt i sin egen region.

Två separata fulla VineLogic-körningar på slutlig bank 2, med root-cut och syntetiskt uppsatt teststate, kräver **4493 och 4509 CPU-cykler** före bankretur. Fyra efterföljande assertionsprober redovisas separat och ingår inte i dessa tal. Det överstiger ens hela det befintliga TIM64T=31-fönstret (~2000 cykler), innan övriga framekrav kan uppfyllas. Dessa tal är CPU-mätningar; inget uppdiktat Stella-scanlineantal för det syntetiska långt-suffix-fallet påstås.

Dessutom visar samma körningar att den cachade **GirlBlock fortfarande är 2 respektive 3 efter kapningen**, medan nya DirStrip-prober mot den nu rensade kartan ger **0**. Bitmapen är omedelbart rensad men hindermasken är inte atomärt korrekt. P2 som helhet är därför **FAIL**, inte bara ett oprövat långsamt fall.

700-rutors replay av slutkandidaten visar F650=262 och 262 för rutor 2–700, men den är inte ett bevis för ovanstående längre suffix. Världsändringar till följd av tidigare tillväxt och ändrad kapning måste hållas isär från originalekvivalens. Ingen geometrisk entydighet har bevisats för flera icke-konsekutiva grannar; närliggande paralleller, flergrannfall, alla monster/yxa-kombinationer och all rankoberoende funktion är **INCONCLUSIVE/NOT TESTED** utöver de specificerade bitmaptesten.

## P3 — NOT IMPLEMENTED

Ingen ny per-ranka återhämtnings-/färgtillståndsmodell infördes efter ovanstående stopp. Den äldre globala Grace-koden och konstanta ljusgröna tip-färgen är kvar och **uppfyller inte** det senare bindande kontraktet. Ingen mörkgrön/ofarlig 2–3-sekunders återhämtning eller atomär aktiveringsruta påstås vara genomförd. Den andra rankans oberoende fångstförmåga och verklig P1-synlighet med konkurrerande objekt är inte verifierade här.

## P4 — delvis uppmätt, helhetsgrind FAIL/INCONCLUSIVE

- Slutlig kandidat är 16384 byte, fyra F6-banker; ingen mapperändring eller extra RAM.
- RamEnd=$F8: 120 RIOT-variabelbyte, åtta byte kvar för stack, inte fria nya variabler.
- Minsta SP i de avgränsade native PC-spåren var $FB (fyra använda stackbyte). Det är inte en fullständig värsta-fall-stackbevisning för hela spelet.
- Slutlig bank2 CodeEnd=$FF68; **24 byte** återstår före stubbgränsen $FF80. Initial andra variant nådde $FF98 och assemblerns spärr; dessa felloggar/listor är arkiverade. Efter tabell-/kodkompaktering byggde den utan att flytta stubbgränsen.
- P1 CodeEnd=$FF56; original $FF38 och HStrip $FF3E. Alla siffror kommer från respektive matchande ROM/LST/SYM, inte gamla symbolregister på nya bytes.
- Lång kapning överskrider befintlig uppdateringstid; GirlBlock är stale. Ingen ny vblank/overscan-fördelning eller fördröjd spelhandling har införts för att dölja detta.
- Full PF-/TIA-deadlinekontroll, dörrbandens pixelregression, färg/fara-atomik, P1-multiplexering och värsta tillväxt-/kapningsfall är inte godkända. PAL/hårdvara är inte testade.

## Delkravsstatus och stopp

| Del | Resultat |
| --- | --- |
| P0 exakta original-/HStrip-byggen och föreskriven replay | PASS, utvecklarscope |
| P1 begränsade mask-CPU-differenser | PASS 39240 fall |
| P1 F650 262 rader | PASS för fixture |
| P1 inga oavsiktliga världsförändringar | FAIL, fem rutor |
| P2 prefix/suffix på sex angivna fixturer | PASS för bitmapresultat |
| P2 omedelbar korrekt helhetsuppdatering inom budget | FAIL, cykler + GirlBlock |
| P2 alla geometriska/aktivitetsfall | INCONCLUSIVE/NOT TESTED |
| P3 per-ranka återhämtning och färg/fara | NOT IMPLEMENTED |
| P4 sammanhållen hårdvarubudget och rastergrind | FAIL/INCONCLUSIVE |
| P5 teknisk blockerare med källor och råbevis | Levererad, inte produkt-PASS |

**STOPP → MAIN.** De två prövade vägarna ger ingen korrekt sammanhållen lösning inom den befintliga standard-F6-layoutens timing. Detta är inte ett bevis för att varje tänkbar F6-algoritm är omöjlig. Ingen tredje representation, extra RAM, kort maxlängd, kartintegration eller canonkompromiss infördes. Slut-ROM:en är en **känd icke-konform feasibility-kandidat**, inte en rekommenderad spelversion. MAIN kan bedöma fortsatt algoritm-/budgetarbete utifrån motexemplet.

## Leverans och reproduktion

Alla ändrade källor och final ROM/LST/SYM finns i experimentkatalogen på den auktoriserade grenen. Denna evidenskatalog innehåller:

- `matching-source-build-snapshots.zip`: fullständiga src/assets/build.sh samt matchande bank0–3 BIN/LST/SYM och kombinerad ROM för original, HStrip, P1 och slutlig kandidat.
- `native-raw-logs.zip`: alla sex instrumenterade Stella-körningars ursprungliga stdout/stderr, inklusive full PC/cycle/timer-data.
- CPU-drivers, maskdifferensloggar, fulla motexempelfixturer, råa cykelresultat, ROM-identiteter och sammanfattningar.
- Pinned Stella-patchskript, konfigurations-/kompileringsloggar och `REPRODUCE.md`.
- `SOURCE_DIFF.patch` och SHA-256-manifest. Arkivens CRC kontrollerades.

Drive-uppladdning är inte tillgänglig. MAIN behöver vid behov arkivera exakt GitHub-leverans och verifiera hash före separat oberoende uppdrag. Relevanta originaladresser:

- MAIN VIII B01: https://docs.google.com/document/d/17eKxJyNybLhRoeOAPTgIhMi7zquBJ1J8qw0Kct6cXYU/edit
- Rankbeslut 9 november: https://docs.google.com/document/d/1IFQUsFNPV9oKLKe5TxQwqAt1_zOHEQhqMAAJaFarSNE/edit
- Teknisk studie: https://drive.google.com/file/d/1U5atx9HxzckJ_RL9MkSyF9dEYioL4Y2B/view
- Tidigare CPU/Stella-rapport: https://docs.google.com/document/d/1idQ8ImBBQfxrrBydWBWqyjlJH5-vj5t9nLRj9kkSZHU/edit
- Överlämning: https://drive.google.com/file/d/15-cxfdXuCQVIJIYbQvVErvivIoKm6m3P/view

Ingen ytterligare obligatorisk originalfil identifierades som källblockerare; stoppet gäller de uppmätta tekniska kraven ovan.
