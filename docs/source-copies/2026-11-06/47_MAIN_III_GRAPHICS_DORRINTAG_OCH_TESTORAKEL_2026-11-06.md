# THE CABIN – MAIN III | Status/Beslut 47 – GRAPHICS dörrintag och begränsade testorakel

Datum: 2026-11-06. Klass: MAIN:s egen fil-/pixelgranskning och frysning av **testkandidater**. INTE oberoende ROM-verifiering; INTE gameplay-/Steg 3B-promotion.

## Källor och authority

- Officiellt användargodkänt dörrutseende (MAIN II beslut 10): https://drive.google.com/file/d/1V6zCflzbjqRY8awQ5kcuxI3UfLKwZKi6/view
- Senare normerande vänsterhängning (beslut 11): https://drive.google.com/file/d/18oxaI2fyrs9V78SJw3tsYGjdCxC7zDNL/view
- MAIN III status 46; bara grafikförberedelse var auktoriserad: https://drive.google.com/file/d/1zYcl6orRdq8_mC1lbGdLq3sOcpX3fFpC/view
- Steg 3B gate (MAIN II beslut 36): https://drive.google.com/file/d/1cYTuQQcFM6Y8JSve0Us-iWGHzjpDn5CO/view
- GRAPHICS originalrapport: `TheCabin_GRAPHICS_Dorrgranskning_MAIN_III_2026-11-06.md`, 7415 byte, SHA-256 `123ff03c40f7024b68fe1fc2ca5b663dae85cc7a4de2ec90170bd9d50ec56394`; https://drive.google.com/file/d/1vvoX3647Vs535vAOG9JDvhoW1lEUL3p3/view
- GRAPHICS kandidatorakel ZIP: `TheCabin_GRAPHICS_Dorrkandidater_v0_2_MAIN_III_2026-11-06.zip`, 88347 byte, SHA-256 `afd206f14f90a24996dbc873e8260063df38dc729e3b94e63a837db1960cd6f4`; https://drive.google.com/file/d/17Fikk2Lrw9nZpXi3sWgSFHjUdjJsLEMK/view
- Ursprungliga v0.2-dörrpaket: `TheCabin_Door_Hinge_v0_2.zip`, 37950 byte, SHA-256 `dd37b535466e47485803fb52856840bd112f25f15244e077d3e244408a72450f`, https://drive.google.com/file/d/1zN5kLjFlLKiCTyNZjOxE9JP_xF_RH6In/view
- Ursprungligt P2X-scenpaket: `TheCabin_P2X_Door_Vine_Scenepack.zip`, 23267 byte, SHA-256 `93478d24f29aa2555b983bd089043c97eb2c7c356518eeb2578ae8ea06b4e0fa`, https://drive.google.com/file/d/1g7gYEiGUB2n93Ikd4tTKTAUu0ykG_4XT/view
- Oberoende original Steg 3B-verifiering med ROM, CPU/RAM och Stella-PNG: https://drive.google.com/file/d/1AWb7TMuG5_H2wgnKxr0pC_Exgg4Q0jGC/view

## MAIN III:s egna mottagningskontroller

Alla fyra Drive-filer hämtade; storlek och SHA-256 kontrollberäknade och stämmer. ZIP CRC PASS i tre arkiv; GRAPHICS-paketets `SHA256SUMS.txt` 30/30 träff. Inbäddade båda original-ZIP i GRAPHICS-paketet byteidentiska med de två separata Drive-originalen.

PNG: 160×192 pixlar. I båda familjerna `hinge` (ren stuga) och `p2x` (statisk stuga + rankor) är ändringsbilden relativt D00_CC exakt:

| Kombinerat läge | Väst | Öst | Ändrade pixlar i bakgrund |
| --- | --- | --- | ---: |
| D00_CC | Stängd | Stängd | 0 |
| D01_OC | Öppen | Stängd | 208 |
| D02_CO | Stängd | Öppen | 208 |
| D03_OO | Öppen | Öppen | 416 |

Västmask har omslutande rektangel x16–43, y87–104. Östmask x116–143, y87–104. Maskerna är disjunkta och D03 är exakt deras union; **inga övriga bakgrundspixlar förändras**. Västdörren är vänsterhängd sett inifrån, gångjärn söder/nederkant, horisontellt blad inåt vid y101–104; östdörren gångjärn norr/överkant, inåt vid y87–90. Golvfärgad öppning och brunt blad är *grafiska kandidater*. I P2X förblir 568 gröna kroppspixlar och 32 ljusgröna spetsar oförändrade. `hinge/D00_CC_160x192.png` är dessutom pixelidentisk med fryst original `D00_CC_160x192.png` i Step 3B-källimporten.

### MAIN III:s P0-kontroll mot verkliga frysta Steg 3B-Stella-bilder

Ur oberoende originalarkivs `audit.json` väljs `B/center_000`, `B/west_slide_000` och `B/wall_slide_000`; bilderna verifierades som 320×228 horisontellt dubblerade och beskars y14–205 till 160×192. Deras exakta bakgrundsskillnader mot `hinge/D00_CC` utgör enbart P0:s gulaktiga 45 bildpixlar, ingen ny pixelkonstruktion. Samma frysta 3B-ROM i arkivet har SHA-256 `e8acbbac448d9bd75409d9637989bb7fd86067c8cf73b02c5ded37a7db462502`.

- Centrum `(76,90)`, Idle, `B/B_dbg_b12260aa.png`: P0-korsning med väst-/östmask 0/0; förväntad bakgrundsdifferens vid syntetiskt byte till de fyra lägena 0/208/208/416.
- Västvägg `(28,90)`, Idle, `B/B_dbg_b122a897.png`: P0-korsning med väst-/östmask 4/0 pixlar; 0/204/208/412 synliga bakgrundsdifferenser efter att P0 behålls.
- Östvägg `(124,90)`, Idle, `B/B_dbg_b122a31f.png`: P0-korsning med väst-/östmask 0/3 pixlar; 0/208/205/413 synliga bakgrundsdifferenser efter att P0 behålls.

Egna analyser inkluderade även arkiverade StepB- och övriga positioner. Därför finns **faktiska öppna- dörrmask/P0-överlapppixlar att verifiera**; ett krav på 208 synligt ändrade pixlar även under P0 skulle vara fel. Alla dessa beräkningar är **statiska sammanslagningar av autentiserade originalbilder**, inte nya Stella-körningar. De bevisar inte faktiskt P0-prioritet för en implementerad dörrväxling och inte någon CPU/TIA-timing.

## Beslut 47: avgränsad testmålsfrysning

1. **ACCEPT GRAPHICS** som fullgjort grafik-/källuppdrag och frys `hinge/D00_CC`, `hinge/D01_OC`, `hinge/D02_CO`, `hinge/D03_OO` i dess SHA256-försedda paket som **TEST-ONLY VISUAL CANDIDATE v0.2**. Detta är inte spel-ROM-orakel eller PAL/TV-godkännande. V0.2 är befintligt material; ingen ny dörrdesign låses som canon.
2. Den förut oberoende testade P2X-familjen är en **separat historisk rank-/dörrillustration**, inte framtida 3B:s aktiva bakgrund; 3B:s stuga förblir den rena `hinge/D00_CC`.
3. Fryser även MAIN III:s härledda P0+fyra dörrtillstånd i separat, läsbart ZIP som **STATISKA TESTKANDIDATER**, med tydlig proveniens, SHA256 och både verkliga 3B-bildbeskärningar och härledda kandidatscener.
4. Pixelmålen ändrar inte väggkollision, dörrtimer, spawn, utgång, O01, A/C-beslut, mapper eller 3B-gate. Steg 3A har begränsat PASS; Steg 3B saknar overall PASS enligt beslut 36; R2 F2 PASS och R3 BLOCKED lämnas orörda.
5. En framtida separat auktoriserad teknisk PoC får endast använda dessa kandidater i en egen gren utan att ändra frysta baslinjer. All runtime-korrekthet och normal visning kräver utvecklartest och därefter oberoende VERIFICATION II innan eventuell vidare gate.

**STOPP – detta beslut är en mottagning/testreferens, inte i sig implementationsmandat.**
