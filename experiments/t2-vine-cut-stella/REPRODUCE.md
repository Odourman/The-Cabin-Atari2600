# Reproduktion

DASM 2.20.14.1, Python 3.12, Pillow 12.3.0, py65 1.2.0. Stella 6.7.1 används för riktig F6/TIA/RIOT-körning. Kör härifrån:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
sh build.sh
sha256sum build/TheCabin_VineCut_Diagnostic_NTSC_F6.bin
python tools/test_cpu.py
python tools/analyze_stella.py
```

Förväntad experiment-ROM: `6811ced1b4f1ff140f61e6cb801117f00b3ba2a0bedb32e273330fe1d0322cc3`, 16 384 byte. Testerna använder det aktuella assemblerade bank-2-ROM:et. `analyze_stella.py` kan läsa de medföljande råloggarna utan att starta emulatorn; detta är återanalys, inte en ny emulatorkörning.

Historisk jämförelse byggs med dess eget oförändrade skript:

```sh
sh reference/historical-f6/build.sh
sha256sum reference/historical-f6/build/TheCabin_NTSC_F6.bin
sh reference/06_TESTDATA/REPRODUCE_T2V.sh
```

Historisk hash: `23b8d6f886ce451ff822b497440c7180672feda189e8aa094676101e9222e1c5`. T2V-kommandot kör de gamla DASM/py65-fragmenten, inte experiment-ROM:en. Båda JSON-resultat ska matcha referensen byte för byte.

## Samma observerade Stella

Använd en separat ren Stella-källkopia. Ingen observerpatch behövs för att provspela ROM:en i vanlig Stella.

```sh
git clone https://github.com/stella-emu/stella.git stella-observer
git -C stella-observer checkout bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94
python tools/patch_stella.py stella-observer
(cd stella-observer && ./configure && make -j2)
python tools/run_stella.py "$PWD/stella-observer/stella"
python tools/analyze_stella.py
python tools/run_sdl_capture.py "$PWD/stella-observer/stella"
```

SDL2, libpng, sqlite3, zlib och C++-verktyg behövs för den här Stella-konfigurationen. I molnmiljön återanvändes redan installerade bibliotek från `/workspace/toolchain/root/usr/lib/x86_64-linux-gnu`. Replayskripten dokumenterar detta sökvägsvärde. På en vanlig maskin används systemets bibliotek om denna katalog saknas. De faktiska använda kommandona, miljövalen och exitkoderna finns i `evidence/stella/commands.json` och SDL-spårets motsvarande JSON. Observer-binärens SHA finns i provenance och kommandoraderna. Den är inte en vanlig oförändrad Stella-binär och levereras som källpatch, inte som en förutsatt identisk lokal installation.

Patchen läser endast emulerat tillstånd och skickar controller-/konsolindata från fullständiga textfiler: `frame joy_nibble fire select reset rightA`. Nibblen är aktiv-låg SWCHA-layout, 15 neutral; 7 höger, 11 vänster, 13 ned, 14 upp. Booleska fält är 1 vid aktivering. Fixtures injiceras av ROM:en själv efter reset/SELECT, inte av testemulatorn. Inget PACHINKO-/CABIN13-läge får vara aktivt; skripten rensar dessa miljövariabler.

`CUT_FRAME` ger färdig TIA-buffert, dess scanlines och 128 råa RIOT-byte. `CUT_PC` ger frame-räknare, faktisk CPU-cykel, bank, PC, label, SP/lägsta SP och relevanta RAM-byte. Punkterna kommer ur just detta bygges symbolfiler. Vid överdrag kan Stellas frame manager dela en ROM-loop; läs därför både rå scanlines och tidsintervallet mellan ROM:ens Frame-punkter. `/76` i rapporten är beräknad radekvivalent av mätta CPU-cykler, inte en andra sorts oberoende scanlinemätning.

## Bilder och råbuffertar

Råa `.tia` och korrelerade SDL-`.ppm` är förlustfritt lagrade per spår i `pixels.zip`, med ett inre hashmanifest. Packa upp till spårets `pixels/` för ny bildkonvertering, eller kör Stella igen. `render_capture.py` tar Stellas `src/common/PaletteHandler.cxx` som argument och konverterar råa index med standard-NTSC-paletten. PNG-förstoring är nearest-neighbor; ingen ny spelgrafik har målats.

SDL-bilderna kommer från faktiskt inlämnad software-yta, dummy-videobackend. Frame-numret vid render() är inte automatiskt källbuffertens nummer. `commands-and-correlation.json` verifierar byteidentitet mot rätt slutförd TIA-buffert. Neutrala intervall är avsiktligt längre i detta spår, så att både före och efter hinner lämnas till SDL-renderaren. Bildfångsten är väggtidsberoende; vilka identiska före/efter-buffertar som väljs kan därför variera, medan ROM-tillstånd och emulerade cykler i fasta spår är reproducerbara.

Alla dessa prov är utvecklarprov. Oberoende Verification, fysisk konsol och PAL ingår inte.
