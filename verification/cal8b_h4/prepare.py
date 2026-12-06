#!/usr/bin/env python3
"""Verify exact ROM identity and separately qualify the legacy native observer.
No changes to either cartridge. Input selection is a read-only test policy.
"""
from pathlib import Path
import base64,zlib,hashlib,sys
D=Path("verification/cal8b_h4"); E=Path("evidence"); E.mkdir(exist_ok=True)
g=Path("frozen/TheCabin_G6_NTSC_F6.bin").read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(g)=="e2d4a7de308a8dd18d84c30acbe95e93820352a66c2ff5dcfd9351ec1a68a796"
deltas=[
"eNrtmkloFEEUhsfp7ulZe6Zn7VmSGCfjksSMOUVwO4iCxJN6UkQELx5ERHIQPAhRFGFcECOSkwoiBkQQRcWD4sGDCkJc8KTgRfBgNC7RELCquqqX6iXtRSW+DxKmUvW6X/31Xr2XkFAIAAAAAAAAAAAAAAAAmBVxLmxip2B+DlMiFDhiwEkq1RJFMVUsjpyhYwQanY4eY2O8IKqqKhtnMplT8tFw2LA/jKIsoZbYPLJu4R+xeUmSkoXC2dOW95EXUg8yMlp7WGwhSzI+Ip04VyqpChuXFEVBj5BadBweFgRswcZocSkty7IxHw4faY0Ui8yefESvZPPHTqbT1jEAAAAAAAAAzDkuvYyt3HvxRXTFrtatN9H+rcNj49P1wf2jD9/OVAa27Dsx9kpobjt6401i1d4L49LA7tEnM307Tj34XN88fONdbu3+iYlPmM+ESZ0vOl91vhG+Y6YIPzA/MdPT0z31Wq1a0UrFQj6Xy6qKH9Tl7u7uqpNKWdOiVuRIRGK/9TYalbKJkvKDmmgG+Xw+p2b8YI4tspHwg5r0N5vNvqW9Pd1LFjcane3tbUiMMhYjj8TIpLE/SbwVSRLZXpo9NoIo1tvbVrMQxASfixthHnwamn5+WSRFOh6PIXdFwbEQn4GWc+JYqHngfDVWOc+Ry2YdC7HKTfNBSipJcPqItS0HeTVWtBpkIdGRBng2q+qhh+Th0WV0IuoY64iK/E5c4svyCKQxCiUP+JiNY2JOiIQ4Ujsx7Xqk6qGKI9XwjygYINWIgCae6/g4REKm2B+uIvQmKBQKUSc057VikfqYRkJJFDepk2wSa7Kw0dWVV5ERkphIwiaJEDicVBfw7lEql7USEyadMh5Ls7DqOsndgyqKlEQ8FiWpJLiknBeiS9ZZjkNB2zGDxDPxyJWnEskYbrnHw4LFJf2sl5wOvepcMtB+v6U8feCuNXSxea/1us9YTCGY90R0rsx4J5ABX2V02IFSKZHoOJj0c7UWGXeyaWxmtaCxWV9AcpBcvOTpCo1TM3uZBQtYijIbeoVBZ7VoYR3R0dFBjoorSnavHCdRqznKmN3CGu9+Zd9oVNyCHsmt2Sq+JJh/57adhjJrvbdXfL+Cb7oUsNwbBtZE6Gxjtb5giJSU9Xw3DJoBS71hYD+IAAZ8/2Xq4ihRgnfzhbsvkUdw67ySPri1Xf4Z5+y54j64NVx8x4X90ENJ95/vtmbrHPlWK0CnCQAAAAQFl6/l5lCyTWqgz++wLvFfb381/ibjb4J9Iky/CCffD12Vnh68f0Be/2htaP7gze3Pf36492zZno9319y9PHn72qFNmyt/3Pd/5D9TIqFQzBjU3JMSAIC5xfEN867ceRyaSLwemroeuTM0df5xaGN1UhBBGgAAAAD4i/wCAzlbfQ==",
"eNrt2bFLG1EcB/C7xCMhDYZOHi1iR127mEGQukjDm0qXOkgWhxvTqW7a5tkOBo4MRRAyXPNrvAzloDoKQvskicuRhODiqEmau3JIlJIlvjRL/4FCbb6f5f0ev8cbfr+3/HiKAgAAAAAAAAB/y4uo8nWYQB0A4H6it9q7IEPtVIqXqK0bERkcUCclF5s6upEYReWivadtC24+ClLl46XrMh1cLN2Y8eP6jSiZmqWyT/09bUtkg6fO7B8HHo4PxCwlW9jZT7KT4fdyxTz8kC3oMqb3QY1l+rQTdFm+j1YAAAAAwD2Y/789QB0AAAAAAAAA/vf5f6L//1/H8AgAAAAmy+fekXAfHzWCUKtBHxfmRC8Is5+D1tnvha3/oqYbZmsDmVNlTk2fNqlZjTijbPH8ZMqMjLaummZfBqjmP0m2LiF67jOq6IbGPaoZIe7TbvLSc6aeDw2VW5RLXvrjjbCcOO0Kz1acaVt1Y5QTvh1yQnaYt6iub7i8bq4UW/KuzeXb6itnkXvy0jbVNldvqy+dee7zjnwyM3aEd+0E//HkzdBSzehVnvIL4SBKHq+Qz2tp1rlGZwAA8//IHWQ60qY="]
for name,delta,want in zip(("base","h4"),deltas,("d21b2395707df357815db17c08417f669c93ceb5c42084974e55783490b117f0","d2700358b228bead2501c3a816373f5ee776edb996094cba5e1db82f61392157")):
    q=zlib.decompress(base64.b64decode(delta))
    assert len(q)==len(g)==16384
    g=bytes(a^b for a,b in zip(g,q))
    assert sha(g)==want,(name,sha(g))
    (E/(name+".bin")).write_bytes(g)
    print(name,sha(g),flush=True)
# One explicitly injected fixture, not a naturally reachable state. 117 nonstack bytes.
fixture=bytes.fromhex("2080272b2a82847d01010000302a05050f00000009df0f0200020000000d000100002a0070f8000000000000000000000000000000000000800000000000000001000c3b3b0505323a242800000101f9f9ffff0000000100000000000001000000000000000000000000000000008000000000004000000000000000f0f00202")
assert len(fixture)==128
(E/"fixture.bin").write_bytes(fixture[:117])
