# Reproduce the blocked developer PoC

Run at repository root. Required: DASM 2.20.14.1, Python 3.12.14 with Pillow 12.3.0 and py65 1.2.0. No third-party game code was imported. Py65 is the CPU test dependency; native Stella is a separate instrumented emulator.

## Build and CPU checks

```sh
sh experiments/alpha1-two-monsters/build.sh
sha256sum experiments/alpha1-two-monsters/build/TheCabin_NTSC_F6.bin
# Expected c4379a7b687cbda1bf30494454e9c242e624e48c9d96516a9676d8fb0b2a79c9
```

Extract `matching-source-build-snapshots.zip` into a separate writable directory. It contains `original/`, `hstrip/`, `p1/`, `final/`, each with matching src, assets, build.sh and bank BIN/LST/SYM. Run `sh build.sh` from each variant directory; original, HStrip and P1 were actually rebuilt and byte-compared during this task. Final ROM size is exactly 16384 bytes. Do not execute builds in frozen baselines.

From repository root, with SNAP pointing to the extracted snapshots:

```sh
python3 ci/f650_hstrip_cpu_equivalence.py "$SNAP/original/build" "$SNAP/final/build"
python3 experiments/alpha1-two-monsters/evidence/mainviii-poc1/cut_cpu_probe.py "$SNAP/final/build"
python3 experiments/alpha1-two-monsters/evidence/mainviii-poc1/full_vine_counterexample.py "$SNAP/final/build"
```

The first script writes a local `ci/f650-hstrip-results.json`; its PASS is only the 39240 bounded mask cases. The cut driver executes actual instructions, including verifying each long-path growth candidate using actual Clearance; it is not a host implementation of the cut. The full VineLogic test sets RAM synthetically and fixes the timer read location to 255 to allow execution to return; it measures instruction cycles, does not simulate TIA/RIOT scanlines, and cannot establish a native long-suffix frame length. Mask assertions run after the timed VineLogic section and are counted separately.

## Native Stella 6.7.1

Original source: https://github.com/stella-emu/stella.git, tag 6.7.1; exact commit bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94. Use the three included `pachinko_*_patch.py` files in order: native_input, population, f650_trace. They were retrieved byte-for-byte from repository commit 9ed8184e868c50c8469a8f6f4fd419e63714a292, not rewritten to make results pass.

The tested machine lacked system-install privileges. Signed Debian trixie packages libsdl2-dev, libsqlite3-dev, zlib1g-dev, libpng-dev, xvfb and xauth were downloaded via a private workspace APT configuration and extracted under /workspace/toolchain/root. Runtime libraries already existed. A broken development SDL symlink was corrected to the existing system shared libSDL2-2.0.so.0; no verification was disabled. SDL Debian's multiarch include directory is required. Tested configure/build:

```sh
cd /workspace/stella-f650-native
PKG_CONFIG_SYSROOT_DIR=/workspace/toolchain/root \
PKG_CONFIG_PATH=/workspace/toolchain/root/usr/lib/x86_64-linux-gnu/pkgconfig \
CPPFLAGS='-I/workspace/toolchain/root/usr/include -I/workspace/toolchain/root/usr/include/x86_64-linux-gnu' \
LDFLAGS=-L/workspace/toolchain/root/usr/lib/x86_64-linux-gnu \
./configure --with-sdl-prefix=/workspace/toolchain/root/usr
make -j4
```

Alternatively supply these build dependencies with the environment's supported package installer. Keep all TLS/package verification and inherited proxy configuration.

The actual replays used Xvfb (960x720x24, -ac -nolisten tcp); local Unix display access required an approved command outside the sandbox. Keep the display process alive throughout the run and terminate only that process afterward. Individual replays:

```sh
env DISPLAY=:98 SDL_VIDEODRIVER=x11 SDL_AUDIODRIVER=dummy \
 PACHINKO_CASE=POP_AGGRESSIVE PACHINKO_SEED=2026111007 \
 PACHINKO_DIAG_BOOT_RAND=180 PACHINKO_STOP_FRAME=700 PACHINKO_TRACE_PC=1 LC_ALL=C \
 timeout 90 /workspace/stella-f650-native/stella \
 -basedir /tmp/f650-replay-UNIQUE -fullscreen 1 -vsync 0 -speed 100 -turbo 0 \
 -video software -autopause 0 -plr.ramrandom 0 -bs F6 -audio.enabled 0 \
 "$ROM" > UNIQUE.log 2>&1
```

Use each matching snapshot ROM for old, hstrip, p1 and p2-final. For control use original ROM with PACHINKO_DIAG_SKIP_FIRE=1, and for p1-control the P1 ROM with the same control variable. All six successful runs exited 0 and produced 700 FRAME and POP records. Earlier attempts without usable X11 emitted SDL initialization errors despite returning 0; those were rejected, not counted as runs. Success requires actual frame records, not exit code alone.

Extract native-raw-logs.zip separately to read unmodified raw logs. `analyze_native.py RAW_NATIVE_DIR` reproduces the frame and world-state comparisons. PC counter 649 corresponds to update work for finished presentation F650; REPORT.md describes this boundary and cycle measurements. No normal-pixel/TIA-deadline or P1-visibility proof is implied by a timing record.

The historical .github/workflows/mainvii-f650-hstrip-feasibility.yml does not trigger on this branch. It was not changed and no new Actions success is claimed. This deliverable is deliberately BLOCKED; do not use a successful build or bounded CPU test as an overall gate.
