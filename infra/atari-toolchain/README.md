# Atari 2600 shared toolchain v1 — 2026-12-05

**LOCAL_TOOLCHAIN_SMOKE_PASS / ACTIONS_BINARY_SMOKE_PASS.** Infrastructure only; no THE CABIN production source, ROM or campaign changes. No merge or product qualification. The generic stock Stella is not the game's instrumented observer build.

## Reuse in a new chat

1. Read Drive file metadata and fetch raw bytes (download_raw_file=true, include_base64=false) of [the exact retained archive](https://drive.google.com/file/d/1ynafxW-TcJlP6iwzGXKZRqyXzIQ43mb7/view). Actual Drive readback matched the Actions artifact.
2. Fetch the exact tested [bootstrap](https://github.com/Odourman/The-Cabin-Atari2600/blob/9e47ada8b1296bddcf2706d480f28b4cbfa5962c/infra/atari-toolchain/atari-toolchain-bootstrap.sh) as text. SHA256 e36b3da37b2cae9d51a169c578fe071b5f51789062d5d3c7d9eb531b777d5798; Git blob 45c2a2853159fbfa125cfe8dbdc9068b867606af. Save bytes with final newline. Verify before execution.
3. In the new Linux x86-64 environment, run:

```bash
bash atari-toolchain-bootstrap.sh atari2600-official-binary-toolchain-linux-amd64.zip /mnt/data/atari-toolchain
export PATH="/mnt/data/atari-toolchain/kit/bin:$PATH"
export LD_LIBRARY_PATH="/mnt/data/atari-toolchain/kit/lib"
```

Choose a new destination each time. The bootstrap checks the outer fixed SHA, ZIP CRC, tar SHA, exact coverage of 50 inner files, four binary hashes, ELF64 x86-64, actual ldd dependencies, and runs all three native smoke tests. It uses FFmpeg x11grab, not the original kit/smoke.sh ImageMagick route. No sudo, internet, global installation or production ROM required. Host requirements: Python 3.12+ (tar extraction filter), Bash, file, readelf, ldd, sha256sum, Xvfb/xvfb-run/xauth, FFmpeg with x11grab, ffprobe and ABI-compatible libraries. If a dependency is missing, fail closed; use the Actions fallback; do not silently substitute another emulator.

## Frozen identity

- [Successful Actions run 47496574273](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47496574273), artifact [15923141516](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47496574273/artifacts/15923141516), source workflow commit 48dfd46c45c9bd7ff4d6b798665a25a3b34baa37.
- Archive size 13614509 bytes; ZIP SHA256 b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b; inner tar SHA256 ae8b407a53457589d302ed493bcbf1e5bcadb5631d758c9396be9ca2331561c3.
- DASM upstream executable 2.20.14.1; Debian package 2.20.15~20201109+really2.20.14.1-2; SHA256 cfb23732297a4fe1c8d4a78d44206037d97733aedb2772503bbf029a4aa91291.
- Stella stock 6.7.1 official amd64 deb; upstream deb SHA256 df2479601bf74ff5ed9a0faca39d5889f131db98e5107cc5a5e8e787e8100b0d; binary SHA256 e1f89b28a26528214f4288498811e1356459ad55498e1e0e00925e876515cee0.
- Gopher2600 v0.55.0 official linux_amd64 release SHA256 9ed97d256504cf0c0052444f8f37e49ffd357ff90532b03d90d98c56a4547da5 matches published upstream digest. Embedded Go build info: go1.26.2, GOAMD64=v1, vcs.revision 1b07252776ad92011bfcc3cb7a3fae524f5e1133 (upstream commit message "bumped version to 0.55.0 final"). Tag v0.55.0 points to its immediate successor 184aea439dee407b67d3889501259b09d1a2731f ("bumped version to 0.56.0 non-final"); do not rebuild blindly from the tag and call it identical. Archive's first Gopher version probe used unsupported -version flag; identity instead established by publisher digest and embedded Go VCS revision.
- xdotool binary SHA256 a21dba4297e197ef27035071f6a36061cc8604ac360df19792db99ad3fd9a5f5; libxdo.so.3 SHA256 13b91b899cbbae9030a00405a50c203f66d9adc13796bc22508d3cfbf731a231.
- All binaries ELF64 x86-64. Local Debian 13 glibc2.41: no missing ldd dependencies. Highest imported GLIBC symbol DASM/Stella 2.34, Gopher/xdotool 2.38; GLIBCXX for Stella 3.4.30, Gopher 3.4.32. Host must resolve transitive dependencies too. Do not copy libc or GPU stacks blindly.

## Actual tests

Ubuntu24.04 Actions job 145600928853 SUCCESS. Local fresh bootstrap run on Debian13 x86-64: all pass. DASM two independent identical 4096-byte fixture outputs, SHA256 089971559b94a4f80623be854012ab373a7fc102afb4c3933c14cd2b481e9f73. Gopher 1800-frame baseline + 1800-frame replay, 1 success/0 fail. Stock Stella actual X11 native input: screen 960x720, 289920 pixels red (194,61,60) -> green (61,151,60) while FIRE down -> red after release; 289920 blue pixels unchanged. Before/released PNG SHA256 4adf8957dfee5f862960c77226ee317b607d1acbbe6916f78b96753395282cf6; pressed PNG 83e995846345a4f0803dff154cbcef32834e2bb6e76e587bc5838c574cbab3ef. Original ImageMagick capture failed locally due missing X11 delegate, not emulator failure; FFmpeg recovery and full fresh bootstrap pass. Exact 50-entry manifest and ZIP CRC checked. Negative intake controls rejected wrong SHA and a non-toolchain archive. Scope: smoke only; not a cycle/scanline oracle, authentic audio qualification or G6 campaign.

## Previous sources

- [G6 native historical workflow](https://github.com/Odourman/The-Cabin-Atari2600/blob/6c766688a329cbb8d4e8fab336b9905ebe129135/.github/workflows/gr1-final.yml), successful [47447626931](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47447626931).
- [F650 artifact](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/42840384590/artifacts/13777040900) locally rehashed c056480b899a5831524c511365cfb526d524c6cbc133142b6951ec58f1ce6e8e, no emulator binary.
- [Prior Pachinko Drive archive](https://drive.google.com/file/d/1wrvNqJH7AMB21aZ6goX6nziVbYW-DR1b/view), 07947285822f4a762ce11fb26cefa49ef83fd8c1af7631bebbcd64e8aa143530, CRC and 37055 manifest entries match. Includes Stella 6.7.1 source archive (f5404df20ab4987a6a8b45dd7519fa1aa533b3100736c084b6702baafe263f0f), no executable; local SDL development headers missing. Rebuild separately from commit bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94 for project-specific observers, then independently qualify.
- Separate source-build lane [47496431437](https://github.com/Odourman/The-Cabin-Atari2600/actions/runs/47496431437) not required for this official binary qualification. Do not infer success from the launch.

This package does not authorize Pachinko campaign scale-up, ROM changes, merge, or product release. 
