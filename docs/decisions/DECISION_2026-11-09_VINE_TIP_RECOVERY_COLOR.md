# THE CABIN - BESLUT: RANKSPETS EFTER KAPNING (2026-11-09)

**Status:** BESLUTAT av användaren 2026-11-09 i MAIN VII. Daterat canon-tillägg till Master Spec v1.1 §8, inte en ändring av originalfilen.
**Implementation:** EJ implementerat eller oberoende verifierat. Detta dokument ger inte Codex, ROM DEVELOPMENT eller VERIFICATION ny arbetsauktorisation.

## Bindande spelregler

1. Ett giltigt yxhugg kapar rankan direkt. Den träffade delen och ALLT bortom snittet mot den gamla spetsen ska omedelbart försvinna, både visuellt och ur rankans kollisions- och fångstlogik. Den rotanslutna delen sitter kvar vid fönstret.
2. Den rotanslutna gröna kroppen förblir ett ogenomträngligt hinder för spelare och monster.
3. Den nya yttersta spetsen är OFARLIG i cirka **2–3 sekunder** efter kapningen. Den får under denna tid inte fånga flickan och ska ha **samma mörkgröna färg som rankkroppen**.
4. När återhämtningen tar slut blir spetsen farlig och **ljusgrön samtidigt**, i samma speluppdatering. Först då får rankan börja växa vidare enligt senare bekräftat spelbeslut. Ett mörkgrönt spetsobjekt får aldrig fånga flickan. En ljusgrön spets signalerar alltid verklig fångstfara.
5. Normal aktiv spets är ljusgrön och är den enda rankdel som kan fånga. Ingen färgindikation får vara fördröjd i förhållande till logikstatus.
6. Samma ofarliga återhämtningsperiod och färgsekvens ska gälla när flickan frigörs med tre separata giltiga FIRE-tryck och rankan kapas vid flickan. Detta kompletterar tidigare anti-återfångstskydd.
7. Cirka 2–3 sekunder är ett beslutat MÅLINTERVALL, inte ett låst exakt antal NTSC-/PAL-bildrutor. Exakt tid och små eventuella variationer bestäms genom speltest utan att förlora den tydliga färg-fara-kopplingen.
8. Den andra rankan påverkas inte av kapning/återhämtning. Övriga fastställda regler (två fönsterrötter, långsam tillväxt, ingen förgrening, monster prioriteras av yxan, tre separata frigörelsetryck) består.

## Källrelation och supersession

- Källauktoritet: användarens uttryckliga godkännande av 2–3 sekunder och efterföljande krav att spetsen inte ska bli ljusgrön förrän farlig, 2026-11-09. Denna fil är arkivkvittot för dessa beslut.
- Original: 01_CANON_MASTER_SPEC_v1_1_ORIGINAL.md / Master Spec v1.1 §8 säger direkt kapning och att bara ljusgrön spets får fånga. Detta behålls och PRECISERAS av det nya beslutet.
- Senare beslut ersätter äldre implementationsantaganden om att nya spetsen är omedelbart fångande/ljusgrön efter kapning.

## Tekniskt faktaunderlag - inte byggstatus

- Exakt studerad F6-källa: experiment/mainvi-monster-start-1s-5to10s-20261108, commit d6bfb7c40a8bd0d11a538ad31a6934a3c770da38.
- combat.inc / ShowTip: samma P1-sprite och TIA COLUP1 ($07) används. I aktuell kod skrivs TipColour=$CE ovillkorligt för spetsen, utan säker/farlig färgskillnad.
- vines.inc / CaptureCheck saknar separat per-ranka-kontroll för nybildad spets återhämtningsperiod; växer/capture måste samordnas med renderingen.
- RetractStep tar bort en cell per anrop och VineLogic gör högst två retraktionsanrop per bildruta. Det uppfyller inte utan vidare beslutet om omedelbar borttagning av godtyckligt lång avkapad svans.
- Nuvarande growtimer återställs till 120+(VineRand & 63) bildrutor, men denna timer i sig garanterar inte att farlig färg/fångst aktiveras atomärt i rätt bildruta.
- Ny sprite bör inte behövas för endast färgbytet. Men extra tillstånd, 128 bytes RAM/stack, VBlank/TIA-cykelbudget, multiplexering/flimmer och NTSC/PAL måste byggas och mätas innan det kallas genomförbart.

## Acceptanstester inför en särskilt auktoriserad ROM-implementation

- Efter giltigt hugg på kort och lång ranka: avkapad svans synligt/logiskt borta i samma uppdatering; kvarvarande rot blockerar fortfarande och andra rankan oförändrad.
- För alla bildrutor under återhämtningen: mörkgrön spets och inga fångster. Kontrollera bildrutor nära början och slutet av 2–3 s-perioden.
- Exakt vid aktiveringen: både ljusgrön färg och fångstförmåga slår om i samma frame, vare sig flickan står nära eller går in i spetsen.
- Efter tre giltiga FIRE-tryck under fångst: samma återhämtnings-/färgkontrakt utan oavsiktlig omedelbar återfångst.
- Testa båda rankor, flera samtidiga P1-objekt, samtliga fyra dörrlägen, TIA-scanline, RAM/stack, Atari NTSC och PAL när faktiskt tillgängligt. Skilj mellan faktiskt körd emulator och statisk analys.

**Gate:** Endast dokumentationsbeslut. Ingen kodändring, byggd ROM, merge, promotion eller oberoende VERIFICATION. Om integrationen inte ryms inom F6 ska MAIN få konkret tekniskt blockeringsbesked innan någon designkompromiss görs.
