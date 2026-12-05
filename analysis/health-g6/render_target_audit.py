"""Recalculate the archived P3 target-7 TIA mask comparison."""
import json
from pathlib import Path
import sys
import zipfile

import numpy as np
from raw_audit import analyse, manifest

archive, output = map(Path, sys.argv[1:3])
with zipfile.ZipFile(archive) as evidence:
    prefix = 'target-7/'
    entries = manifest(evidence)
    palette = np.array(json.loads(evidence.read(prefix+'palette.json')), dtype=np.uint8)
    result = analyse(archive, prefix, evidence, palette)
output.write_text(json.dumps(result | {'manifest_entries': entries}, indent=2))
