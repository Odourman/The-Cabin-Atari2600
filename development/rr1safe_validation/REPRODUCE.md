# Offline reanalysis (no new native campaign)
Use Python 3 with assertions enabled; exact archive hashes in REPORT_TO_MAIN_XIII.md. From the extracted evidence directory, run sha256sum -c SHA256SUMS.txt before any generated outputs are rewritten. The approved toolchain comes from the user's shared Drive folder. Full baseline and candidate source/build snapshots are included; run fullgame/build.sh with the approved DASM (see original build logs). Do not use repository root fullgame as G6 source.

Extract the five native archives into native/A, native/B, native/REACHABLE, native/DIAG and short, respectively. Raw files can coexist with the included derived results. Verify each archive's own SHA256SUMS.txt first (check before adding outputs). For AB, link native/AB/original and candidate to ../../short/fixture-original and ../../short/fixture-candidate, and native/AB/tape.bin to ../../short/fixture-tape.bin. The existing actual script outputs are included; run only when reanalysis desired:
```
python3 compare_native.py native/A 6030 natural A
python3 compare_native.py native/B 6030 natural B
python3 compare_native.py native/REACHABLE 3665 natural reachable
python3 compare_native.py native/DIAG 14 fixture diag
python3 compare_ab.py native/AB 14 fixture AB
python3 deadlines.py
python3 startup_safe.py short startup-analysis
```
For the model extract HEALTH WCET ZIP as THE_CABIN_G6_HEALTH_WCET_EVIDENCE and HEALTH project review ZIP as THE_CABIN_G6_HEALTH_PROJECT_REVIEW. Those archives are frozen dependencies, not new outputs. The model scripts expect those names and baseline1/fullgame, candidate/fullgame. Execute model_safe.py then native_anchor_safe.py. For observer_check.py, place original RR1_MONITOR_{A,B,REACHABLE,DIAG}.zip in parent of this evidence directory; these are the prior immutable RR1 raw monitor artifacts, not SAFE reruns. Compare scripts may overwrite derived JSON/CSV outputs. The initial checker was too restrictive for WSYNC shifts and omitted AB dead scratch; archived separately. The original CI capture run failed at missing compare.py after both captures; use corrected offline checker, do not interpret CI status as success.
