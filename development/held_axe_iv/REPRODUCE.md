# HELD AXE IV / isolated recovery
No integration. Original exact III CORE: https://drive.google.com/file/d/1OEw4eBg-sHBfeM6nuG9065Je_D8-5iwX/view, SHA-256 3a10b62b5658648ed21cc739e9ba5e3be34794b8f53a8141d4a30a636ec1390b. Read archive MANIFEST.sha256 (590 entries). Extract it to original/. Official toolchain V1 from https://drive.google.com/file/d/1ynafxW-TcJlP6iwzGXKZRqyXzIQ43mb7/view, SHA-256 b33c322b4671e0b8343373d859f60b34105e1941a2d64c29c8a41dd44e36794b. Unzip to kitpack/, verify inner tar.gz.sha256, untar to kitpack/kit, verify SHA256SUMS.txt. Use original approved X11 helper https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view SHA-256 9f9ea24ba4455e2def84802a656775fabded7c90c19975fad296593804427c37. Actual host used Xorg dummy compatibility launcher (not Xvfb); then actual approved helper ran unchanged, SMOKE_PASS. Host wrapper archived only as host support; use real xvfb-run when present. Original exact observer 2dac0a4ab1881030da14f75c9ee26ace08c153d95cda1ef1d0010b490f9b781c.
Extract CORE IV and all RAW IV into a new directory; each manifest is part-specific, verify before merging. Existing archived runs/source are immutable evidence. For rebuild, make new scratch directory with original/ and kitpack/; copy work/ scripts and fixtures/tapes (or re-use exact original ones), observer from original/observer, and create work/kit/kit symlink to kitpack/kit. Do not copy four existing assembly trees into fresh rebuild workspace, implement4.py creates them. Run:
```sh
python3 work/implement4.py
python3 work/model4.py
mkdir -p work/logs work/scans3
python3 work/native4.py base
python3 work/native4.py arms
g++ -O3 work/scan3.cpp -lz -o work/scan3
g++ -O3 work/scan4.cpp -lz -o work/scan4
python3 work/rescan4.py
python3 work/audit4.py
python3 work/verify4.py
```
For Xorg host adapter, prepend host-x11/ to PATH before native runs. Base replay actual same archived fixture/tape, negative cases shortened to 24 frames, not changed fixture or tape. All other runs full original selected lengths. audit4.py uses numpy and exact original scans3 rows; source of observer is original CORE. scan3.cpp raw bus checks each physical ROM read (except bank hotspots), stack-reserve writes and all frame events; scan4.cpp checks phase-local reads/writes, TIA sequence, actual table indices and dummy reads. TIA hash includes ordering/register/value except WSYNC strobe data normalized; PCM frame-aligned raw signed 16-bit. No independent WCET or physical Atari proof. No integration.
