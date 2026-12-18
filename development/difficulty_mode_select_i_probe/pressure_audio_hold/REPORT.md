# THE CABIN | DIFFICULTY & MODE SELECT I
ROM DEVELOPMENT till MAIN, 18 december 2026. **P AUDIO FAIL / HOLD / STOPP** enligt 7831334044. Ingen integrerad kandidat.

IV 3b3fe693e1a724de0d818c4c79d48e1ee7f6f0fb, ROM 26e76960dbc6f2603b13c25655bf4cec7f79856692248dce5428a94e3d3169a9. Återanvände checkpointens SMOKE_PASS, V1 DASM 2.20.14.1, Stella 6.7.1, Gopher2600 0.55.0 och IV CORE cfcc475d106caf3a84083486f887d143e2402a287180db5a011e7ee96b77d9be. Observer från IV CORE 2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c. Kvalificering begränsad till tidigare IV-instrument och återspelade mätfall, ROM-läsning, fixture, input och repetition. Ingen oberoende verifiering.

## Implementerad P i karantän
Två rena regenererade byggen med build.sh ger 1f0ce2887aa78b14090d3a94f6bb49e5aa72b0acefe5b174363032998573f28c, 16384 byte NTSC F6. Bankdiff 0/0/0/222. Ingen ny RAM, gate eller timer. FD7C–FEA4 är 297 EA. IV:s aktiva hastighetsväg via C1EnterBias bevarad. Tidigare överhoppad kod F331–F35A rymmer 42 byte, övre nibble RNG-mask och nedre bas minus ett. F453 väljer min(minut,6) plus 0/7/14 för dörrklass och 21 för Expert. F8B6 avkodar med Tmp före Contact. F8CC ger mättad bonus via F86A. Init använder F9F0–F9F5 och befintlig slotkorrelation. Inga retroaktiva timerändringar. Se patch, sym och listing för exakta adresser. Ingen fullständig liveness- eller WCET-kvalificering.
 
6502-modell på ROM gav rätt resultat för 45056 laddningar, 22528 stängningar, 512 starter. Minuter 0–7,14,15,99. 20 emulatorpar inklusive repetitioner. Sju IV-vittnen reproducerade med P, VB max 2591/2600. Diagnostiska prov. Ingen slutsats om naturlig nåbarhet. Äldre II→III PCM-avvikelse och guardbegränsning kvarstår.

## Ny blockerare
Expert predecessor från IV ändrades endast i HP0 till 1, MinBin till 0 och Rand till 14. Se extra/same14.bin. Samma 117 byte efter varje frame 11–24 i båda körningarna, även timern efter kill. Före injektion skiljer starttimrarna. RGB, P1, input och audioordning/värden matchar. Frame 13 AUDC0, AUDF0, AUDV0 förskjuts från 221653/221660/221674 till 221700/221707/221721. 987 av 12109 PCM-prov skiljer sig från frame 13. Repetition gav samma utfall, med byteidentiska analyserade PCM-prefix per arm. Filerna innehåller även oregelbundet långt ljud efter stoppmarkören, uteslutet via frame-metadata. Max VB 2515, OS 1092, stack 6, 262/192 i mogna frames. 58 SAFE_HOLE och 58 SAFE_FORBIDDEN_READ i detta P-fall. Ingen generell guard-PASS. Med enbart HP0 ändrat fick Classic +39 och Expert +48 cykler, 4104 avvikande prov per läge. Ingen bedömning av hörbarhet.

SetDoorWait ligger före PlaySfx vid dödande träff. Ett försök att återanvända IV:s tidsvägar med scratchlagring och flytta P-beräkningen efter ljudet nådde F947, 71 byte över F900. DASM exit 17. Försöket är obyggbart, dess fas är inte uppmätt. Inget bevis att alla lösningar är omöjliga. Förslag till MAIN är avgränsad granskning av plats och cykelbalansering för kill-vägen. Ingen ljuddispens antagen.

## Reproduktion
Använd ny katalog work med IV CORE uppackad till core, godkänt kit i kit/kit och build1 som kopia av core/intwork/integrated. Lägg paketets skript i work. Kör bash P/build.sh med kit/bin i PATH och python3 model.py P. I ren körkatalog utan arkiverade runs, scans3, fixtures eller tapes kör python3 test.py build1 P, därefter match.py, match14.py, repeat.py och summary.py med python3. Kräver IV:s fungerande X11-adapter, g++, zlib och numpy. jobs.json visar relativa vägar. Arkiverade loggar kan innehålla ursprungliga absoluta sökvägar. Fulla busspår regenereras vid körning. Paketet innehåller extraherade CSV och centrala råinspelningar. phase_exact.py återskapar placeringsfelet.

M, integration, fulla regressionsprov och gameplayfilmer saknas. Ingen speltestgrind, merge eller promotion. Behåll IV.

[Drive-paket](https://drive.google.com/file/d/1fCaCRtjKsiskE5Xi5l9d6gg42j4AgQwX/view) SHA256 a600f7a2c6a8ce553be98f8d50d326a1fd5948a7fbe6190c7393a866096df64b
