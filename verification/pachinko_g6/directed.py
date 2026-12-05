"""Use observed previous-frame native RAM as the one-shot directed fixture.
Both arms in one mode start from same 117-byte live payload, stack untouched."""
from pathlib import Path
import json
E=Path('evidence');E.mkdir(exist_ok=True)
# Source: original developer G6 native mode B frame1424, mode A frame1480.
# Both have two live monsters, pending input, right aim, subsequent monster hit.
w={'B':"60b00b0962ba222e04050000462a02028f000000008e8f000a003da5f40707011411e0c0e0c0c015160507ff00000000000000fc1f070f0e80070f071f3e0000010000131b02020a4f282900000101b7a8b93000000001010044f40000000004fef6ff1e0200005429070f014f290c00000200000000000000005a60d2f27af0",
'A':"50f00a0852fa60370c0700001c290303c60000000015c600090153a6f4074001171ae0c0e0c0c0c0e0c0e00000000000000000f8ff070f0e80070f071f3e0000010000182601030025282900000101b2c0f4c0030000010100b08c00000000009bf6ff1e02f000000000000100000c00000000004000000000005a6097f37af0"}
for mode,raw in w.items():
 q=bytes.fromhex(raw);assert len(q)==128;(E/f'target-{mode}.bin').write_bytes(q[:117])
q=json.loads(Path('frozen/focused.json').read_text())['worst']['new_overlap_timing'];(E/'witness.json').write_text(json.dumps(q,indent=2));(E/'timing-witness.bin').write_bytes(bytes.fromhex(q['ram'])[:117])
