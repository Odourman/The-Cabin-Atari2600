from pathlib import Path
import sys,hashlib,json
a,b=(Path(p).read_bytes() for p in sys.argv[1:3])
assert len(a)==len(b)==16384
assert hashlib.sha256(a).hexdigest()=='f0f695f60161c847aa8cb9a8302dac58acb2918aac6d5ac1c481bda65d208ed5'
assert hashlib.sha256(b).hexdigest()=='9ec5e3a23ac9e808d0ec8b7e0a79700664b8cbc277f4464ad52c8e610b5dbfd5'
expected=bytearray(a)
for offset,pose in [(0x6c3,[0x0c,0x10,0x38,0x14,0x28,0x44]),(0x727,[0x0c,0x10,0x38,0x30,0x18,0x28])]:
    expected[offset:offset+12]=bytes(z for x in pose for z in (x,x))
assert b==expected
diff=[i for i in range(len(a)) if a[i]!=b[i]]
assert len(diff)==24
print(json.dumps({'base_sha256':hashlib.sha256(a).hexdigest(),'candidate_sha256':hashlib.sha256(b).hexdigest(),'changed_bytes':len(diff),'offsets':[hex(i) for i in diff],'bank1_2_3_identical':a[4096:]==b[4096:],'unchanged_bytes':len(a)-len(diff)},indent=2))
