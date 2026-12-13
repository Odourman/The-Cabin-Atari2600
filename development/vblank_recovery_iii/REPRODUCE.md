# Reproduction (ROM DEVELOPMENT, not independent verification)

Extract SOURCE and TECHNICAL into one clean working directory. Raw archives into same root (paths retain core/runs, r1/r2). `MANIFEST.json` in each archive lists original member SHA/length; check against archive before extracting to common directory (top-level manifest names collide, so verify each in its own temporary directory). Exclude unsealed runs from scores. Prior original base witness raw is not duplicated; use exact OPT II takeover evidence.

Required immutable inputs:
- OPT II CORE https://drive.google.com/file/d/1ZmVSCCZRdxcrx0jna4V-X_FDaJhQADjO/view -> extract into core/.
- HEALTH https://drive.google.com/file/d/1RFt6c_noI2y_LWrNgqxC7RrKjN8PQ11V/view -> health/.
- OPT II takeover https://drive.google.com/file/d/16hJawpchvBczqi5Xm3-luCNETRpw1qQM/view -> takeover/.
- approved toolchain https://drive.google.com/file/d/1ynafxW-TcJlP6iwzGXKZRqyXzIQ43mb7/view, X11 bootstrap https://drive.google.com/file/d/1gRmPef2MdPmMY-9YrJYJRSOFPG-vaeNC/view. Verify hashes in REPORT.md, inner kit manifest, unpack to tc/kit (kit/bin/dasm etc). Run `bash atari2600-x11-bootstrap.sh "$PWD/tc/kit" "$PWD/new-smoke"`; require SMOKE_PASS. Export PATH and LD_LIBRARY_PATH for full builds. Tools: python3, numpy, Pillow, Xvfb, xdotool, ffmpeg, ffprobe, native DASM.
- Restore original observer from GitHub Actions artifact 16112302969 according to core/restore_observers_rr2.py; verify both hashes. Prior CORE restoration paths see immutable OPT II REPRODUCE.md. `core/prior -> dev/prior`, `core/kit/kit -> ../../tc/kit`, `core/dev/prior/src/base -> ../../../src/base`, `core/src/{T,I,TI,Q,D,L,QDL} -> ../../variants/<name>`. Never overwrite the frozen source.

Build and qualify in sequence (use clean output paths when rerunning native; remove/move existing completed run folders only in disposable reproduction copy, not evidence):
```
python make_variants.py base T I TI D L
python qualify.py axe T I TI
python native.py T I TI
python qualify.py door
python qualify.py rect
python native.py D L
python make_variants.py Q
python qualify.py axe Q
python native.py Q
python make_variants.py QDL
python native.py QDL
python full_model.py T I TI Q D L QDL
python compare_native.py
python adversarial.py
python extended_native.py gameplay
python extended_native.py adversarial
python compare_extended.py gameplay
python compare_extended.py adversarial
python native_calibrate.py
python layout.py
xvfb-run -a python core/ui_opt3.py
python core/ui_audit_opt3.py
bash gopher_candidate.sh
python make_media.py
```
The inherited baseline `takeover/native/combined_*` must be available to compare_native/full_model. `core/health/closure/audit/` has preserved exact fixture and tape files, core/dev/ and core/archived/ the previous input tapes. The supplied technical pack contains the new/changed scripts and small inputs (including prior dependency subset); use the immutable CORE for inherited files. For direct full generation, export toolchain PATH and LD_LIBRARY_PATH; copy variants/QDL to fresh folder and `bash build.sh`; expected ROM SHA in REPORT.md. Exact branch placements and ROM hash required. `native.py`/`extended_native.py` skip existing completed lanes, so use clean reproduction directories to obtain fresh tests. Actual artifacts in raw archives, not an instruction to treat model output as native evidence. UI live input timing may vary slightly, require semantic checks. Raw negative diagnostic and intermediate results deliberately preserved. 
