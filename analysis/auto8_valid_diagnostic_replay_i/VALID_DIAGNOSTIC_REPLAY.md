# THE CABIN – HEALTH / AUTO8 VALID DIAGNOSTIC REPLAY I
2026-12-15. VALID_BOUNDED_REPLAY_COMPLETE / B_COMPATIBLE_2697_REPRODUCED / AUTO8_REGRESSION_CONFIRMED_IN_DIAGNOSTIC_SCOPE / FOUR_BYTE_SWAP_NOT_RECOMMENDED_STANDALONE / TECHNICAL_HOLD / STOPP → MAIN.

## Mandat, identitet och instrument
MAIN #47 kommentar 7751066889. Exakt VII SHA256 9d7f3ebf9e6189a15430502c1bee07e1c202360a818edf1562fc47d281d3049d, AUTO8 I cf8683a292800299e6f790f859c3d1188e347498bbb1adafdd7963a7bb6f2a1d, NTSC F6 16384 byte. Originalarkiv b83b2e4418d630abe43439b20e7c3e7b193a1db23f3bd608e38180b608137780, 356/356 manifest PASS. Gemensam V1 kit b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b, X11-helper 9f9ea24ba4455e2def84802a656775fabded7c90c19975fad296593804427c37. Ny faktisk SMOKE_PASS, DASM2.20.14.1/Stella6.7.1/Gopher0.55.0. Exakt arkiverad observer 2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c från VERIFICATION_CORE.zip SHA4252beb1ad047e350154ea992f5e04ae86ad02334513558cbe7ad8ef05b307f8. 34 complete, 23 unika prov +11 recorded-input repeats, 680 frames (578 mogna), 40/40 fixture-readbacks exakta, 11/11 inputkvitton och analyserad frame-evidens identiska. 578/578 raster262, två polls, bit7 klar; absolut timerstart+elapsed och WSYNC-busswrite/resume matchar. 8780959 nonhotspot ROM-läsningar och 7502 hotspots korrekta. 2486 SAFE_HOLE ROM-värden match; 2462 SAFE_FORBIDDEN_READ varningar bevarade. Ingen generell ny guard-/pixel-/PCM-/hårdvarukvalificering. Inga modifierade spel-ROM.

## Mätresultat
| Prov | Normal VB/OS | Expert VB/OS |
|---|---:|---:|
| VII manuell, ljudnoll |2621/1118|2621/1118|
| AUTO8 manuell, ljudnoll |2621/1130|2621/1130|
| AUTO8 auto-due, ljudnoll |2621/1130|2697/1130|
| AUTO8 fresh Cool4 Swing2 |2621/1130|2621/1130|
| VII fresh Swing2 |2621/1118|2621/1118|
| AUTO8 held Cool1, ingen attack |1619/1203|1619/1225|
| VII local successor (frame12)|2629/1106|2629/1106|
| AUTO8 local successor manuell/auto (frame12)|2629/1118|2629/1118|

Gamla Expert E/D/D-rader reproducerade separat: VII 2621,2629,2629; AUTO8 auto2697,2629,2629. Första korrigerade engångsfixtur endast DE 65→00, DF 11→00 (offset94/95), auto SHA a1a24399adb86ec1ef595dd1dc0c3cd14a464f61d2e0a8e48cac88c1a1ca42f4. Vid frame11 B Expert Tick207 12:59:59 RunMode40 GRFlags80, Girl60/26, HP3/3 Speed233/233 Acc255/255 Stun0/0, rankprefix 50/44, Timer1/1, SndA/B00/00, PrevFire1 Cool0 Swing0 Input0C. Versionsanpassad oberoende VII-predikatscreen inklusive exakt ROM-tabellcache (688 prefix), 255×15×2 spawnrelationer, mode, fas, lock, Cool/Swing, ljudålder och live timer. Ingen känd konflikt under prövade nödvändiga invarianter. B betyder kompatibel, inte bevisad full nåbarhet. Tidigare naturliga auto-due-tuple 20N/19E, noll dual-live, ingen ny långkampanj. A naturligt prefix före injektion; E gäller gamla frame11; D gamla frame12/13; ej en sammanhängande naturlig historik.

## Två avgörande one-transition witnesses, Expert
Auto antecedent SHA c5df0cb95ab4cb8577a6b953ba557a0e860ff71bc7e24b38851d7d45ad14300a, deterministisk inversion av en utebliven attack: Timer0 1→2, MonDir1→0, Cool0→1, Tick207→206, FrameCnt59→58, Acc0/1 255→22 (255−233, add utan carry), oförändrad PrevFire1/Swing0/Input0C/ljud00. Frame11 B VB1315/OS370 ingen attack; Game tick207, Cool1→0 och låst rörelse. Frame12 B VB2697/OS1130, faktisk autoattack201386, ingen ny injektion. Timerstart201285, WSYNC203408→203478, första poll203982, VBoff204091. Endast 16 phase-local scratch/rendererbytes skiljer från direkt målrad. Replay identisk.
Fresh-positive antecedent: motsvarande inversion med PrevFire1, released Input8C, Cool5, Swing3; Timer0+1, MonDir0, Tick/FrameCnt−1, Acc255−Speed. Frame11 B VB1315/OS360, FireReleased nollställer PrevFire, Game decrement Cool5→4/Swing3→2, latches faktisk held input. Frame12 B VB2621/OS1130, ny FIRE-kant201376, timerstart201285, WSYNC203398→203402, poll203906, VBoff204091. Ingen ny injektion, replay identisk. Full older history före första injektion ej bevisad.
Direkt Expert auto vs fresh: +10 CPU +66 väntan =+76, VB work2569 vs2559, wait128 vs62; 97 över budget2600, 55 nominell timerheadroom. Ljudnoll tar bort12 OS-cykler mot gamla prov men inte VB-försämring. Held-positive vägen väntar till nästa frame (1691/145). Local successor från arkiv och trebytes auto-variant ger 2629 som faktisk avkomma från B antecedent båda modes, bevarar äldre negativa.

## Alternativ B: modell, ej mätning
Fyra operander bank3 F519/F51D/F3E7/F3EB ($93↔$94). Auto due −10 CPU: 2697→2621. Ny FIRE-kant positiv Cool +10 CPU: 2621→2697, fyra cykler slack. Samma resultat för båda native-genererade frame12-vittnena. Högsta värde i de två modellerade B-fallen fortfarande2697. Fyrabytesbytet **inte motiverat som fristående korrigering**; risk att flytta rastermiss till ny kant. Ny konkret B-försämring mot VII +76 är verifierad; MAIN adjudicerar separat om eventuell annan lokal korrigering kan motiveras, ingen implementeras här. VII tidigare kompatibla2629/2600 FAIL kvar, universell WCET UNPROVEN, fysisk Atari NOT TESTED. Inga nya grindar, ingen merge, reserv, timer, balans, grafik, ljud eller produktionskod ändrad.

## Verifierad leverans
[Drive CORE + RAW01–05](https://drive.google.com/drive/folders/1KsChe7X8zr0xGY0ezXepxG-_swkx9QzD). Lokalt komplett ZIP 160874518 byte, SHA847bd518c2859e6cce1fb3d6900271f05a33ece9a992d1fbaefc2bd14c0917f0, CRC och 588/588 manifest PASS. Drive avvisade fullstorleken; uppdelat i sex självverifierbara ZIP, alla lokala CRC/manifest PASS och 6/6 Drive SHA256/storlek readback PASS:
- [CORE](https://drive.google.com/file/d/1tIqpuf63Myk2iSe7Xd45HZZOnWvxJNui/view) 325449 byte, 793bc0d0d9ecce61fad9199fe5933c63779ab2ca7498792e264c0c33e8bf209e, 114 poster inkl fullmanifest/index.
- [RAW01](https://drive.google.com/file/d/1d4JPqJbK9jcftDLS3poOVNaLViv5MdiW/view) 37908381, f3a380ef2367a042a91a1f90498a7f213a6208b7789172fcc0bbcc4f7d5b1c87.
- [RAW02](https://drive.google.com/file/d/1m1UsebyY058HWGkMON6D-x9B4CXvILsw/view) 37718228, 189ce12cd73dce35730a8b834bcc116c3b7d5db35e220b9be3209ef969e20092.
- [RAW03](https://drive.google.com/file/d/1kd2SlKrWj_KpEChiCSfHFFYKEr6gKliT/view) 37784065, 6cc1298ed983e1201ecb424fafa7124b38d9bc48aefed2a91d2253defa7cac94.
- [RAW04](https://drive.google.com/file/d/1T8xYKYjM0GrdIddagPAedJXwezp3WNCr/view) 37708488, 3c6ab400a3cffe105ea8ac6d5bec44bafbe543e1f0d9c647dd7c3924b591f25c.
- [RAW05](https://drive.google.com/file/d/10u_c7-zDskZ9QTC6I9wkc4WXenJ4PaBS/view) 9448099, fde7b11af0cb6fe1e0ee24cd3e01fe898d1cface9df40ac4a1b8ecec90c4b9df.
CORE innehåller full rapport med 23-radig provtabell, measurements.csv (578 mogna frameposter), domain_results.json, results.json, swap_model.json, scripts replay/run/audit/domain/summarize, fixtures, faktisk smoke och REPRODUCE.md. RAW alla 34 traces, input/receipt, loaded ROM, pixel/PCM och reset-state; komplett manifest möjliggör rekonstruktion. Inga ytterligare tester.
STOPP → MAIN.