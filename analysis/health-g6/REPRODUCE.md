# Reproduktion av HEALTH G6

## Paketets ingångar

- `frozen/g6-source.tar.gz` är exakt publicerat, genererat G6-källarkiv. `frozen/TheCabin_NTSC_F6.bin` är den identiska, skyddade referensen.
- `frozen/legal-witness.bin` är Pachinkos 117-byte fixture utan den reserverade stacken. Bildrutor efter en injektion är diagnostiska.
- `frozen/stella-observer.patch` är den tidigare projektspecifika observatörspatchen, återanvänd på exakt Stella 6.7.1 `bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94`.
- `ci/health-native.zip` är oförändrad Actions-artefakt från körning 47515411712. Den innehåller den kompilerade Stella-observatören, rådata och byggloggar. Verifiera dess SHA-256 mot huvudrapporten, packa upp och sätt körbit.
- [Gemensamma toolchainens primärkälla](https://drive.google.com/drive/folders/1Kk5e-WePyS9Abz8On0nRBGpcWVuBvh4F). [Pachinkos evidensarkiv](https://drive.google.com/file/d/1T-btNr28ifAu7LZb4FHXRY3sWutqKANl/view) behövs för att själv räkna om naturliga historiska data och target-7:s pixelmasker. Båda yttre SHA anges i huvudrapporten.
- `p0` och `stella` innehåller riktade råmätningar. `natural` omräknar arkiverade faktiska banor. `natural-probe` är nya controller-only-förlopp. `p3` innehåller det arkiverade målklippet och nya registerbevis.

## Kommandon

Starta i uppackad paketrot. Lägg V1 `bin` på PATH och använd bootstrap enligt arkivets instruktioner. Kör samma källfil från ren katalog två gånger.

```bash
sha256sum -c SHA256SUMS.txt
mkdir -p redo/build-source redo/ci
tar -xzf frozen/g6-source.tar.gz -C redo/build-source
unzip -q ci/health-native.zip -d redo/ci
chmod +x redo/ci/stella-observer
bash redo/build-source/fullgame/build.sh > redo/build1.log
cp redo/build-source/fullgame/build/TheCabin_NTSC_F6.bin redo/first.bin
bash redo/build-source/fullgame/build.sh > redo/build2.log
cmp redo/first.bin redo/build-source/fullgame/build/TheCabin_NTSC_F6.bin
cmp redo/first.bin frozen/TheCabin_NTSC_F6.bin
python scripts/native_p0.py "$(command -v gopher2600)" redo/first.bin frozen/legal-witness.bin redo/p0
python scripts/profile_gopher.py redo/build-source/fullgame/build redo/p0
for case in original release door_timers_zero; do
  python scripts/stella_observe.py redo/ci/stella-observer redo/first.bin "redo/stella/$case" --fixture "redo/p0/$case.bin"
done
python scripts/stella_observe.py redo/ci/stella-observer redo/first.bin redo/stella/press --fixture redo/p0/release.bin --press
PACH_CADENCE=14 python scripts/stella_observe.py redo/ci/stella-observer redo/first.bin redo/natural-probe/period14 --frames 300 --pf
PACH_CADENCE=7 PACH_EXPERT=1 python scripts/stella_observe.py redo/ci/stella-observer redo/first.bin redo/natural-probe/period7 --frames 300 --pf
python scripts/stella_observe.py redo/ci/stella-observer redo/first.bin redo/p3/hinge --fixture redo/p0/release.bin --pf
python scripts/secondary_audit.py redo/build-source/fullgame redo/secondary
```

Gopher-scriptets historiska försök med `STICK LEFT FIRE` ger `unexpected event data` i V1. Använd aldrig dess pressrubricerade logg som bevis för ett tryck. Jämför verkliga FIRE-läsningar i Stella. Vid jämförelse mellan två körningar kan en SDL dummy-körning skriva ett överskjutande trace efter capture-markören. Läs de begärda bildrutorna i `polls.json`.

Extrahera Pachinko-arkivet till `redo/pachinko`. Kontrollera dess manifest innan läsning.

```bash
python scripts/natural_audit.py redo/pachinko/originals redo/natural
python scripts/render_target_audit.py redo/pachinko/originals/G6_CLOSURE_DIRECTED_A.zip redo/target-7.json
ffprobe -v error -show_streams -show_format p3/target-A-seven-frame-gap.mp4
```

Rådata och rapporten specificerar vilka kontroller som hör till vilken rörelsefas. Skillnaden mellan arkiverade, färska controller-only och injicerade tillstånd är avgörande för tolkningen.
