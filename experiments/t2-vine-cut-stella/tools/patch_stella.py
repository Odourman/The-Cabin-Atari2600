#!/usr/bin/env python3
"""Apply included observer/input patch to a CLEAN Stella source checkout."""
from pathlib import Path
import subprocess,sys
r=Path(sys.argv[1]);patch=Path(__file__).with_name('stella-6.7.1-observer.patch')
base=subprocess.check_output(['git','-C',str(r),'rev-parse','HEAD'],text=True).strip()
assert base=='bbef85b3da5ea0f0b6a8d06df5eea7b603bbec94',base
subprocess.run(['git','-C',str(r),'apply','--check',str(patch)],check=True)
subprocess.run(['git','-C',str(r),'apply',str(patch)],check=True)
print('Stella observer/input patch applied. ROM and game RAM are not patched.')
