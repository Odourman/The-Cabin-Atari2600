# CP2 publication receipt
Evidence commit: 981ac144ca26332d75d82d2ff8b21bb3b56231e1 (only 15 new paths below development/gfx2lab/cp2; CP1 and frozen H1 untouched).
Drive: https://drive.google.com/drive/folders/11PYidmvXK6NnNF4Df6WGSo3JRF2Uz76E
Core: https://drive.google.com/file/d/1IZTbGuk4cmT8fq3vNFm1RVOuY2WVGGBK/view
31 files in Drive verified against local SHA256, including 12 ZIP archives (431581754 bytes, 792 internal manifest entries verified). Core SHA256 50c151e971f990b8163a3c8d4dfde4e98bde9653d70c3eee9ef171cd5678ab68.
Both proposed source patches apply cleanly to the exact restored H1 sources (dry-run confirmed).
Replay clarification: from extracted CP2 root, use `python producer_cost.py base-fixture f0-fixture runs/h1-expert runs/f0-expert`; `python tia_audit.py base-fixture f0-fixture`; `python static_cfg.py h1`, then lr1-pre-f0 and seam separately. Each ZIP has its own uniquely named .manifest.sha256. Do not mix the two diagnostic patches. No promotion or fullgame integration authorized.
