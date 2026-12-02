"""Directed reconstruction of two exact prior native death frames (not new natural play).
Prior end-of-frame RAM + sampled external joystick values, execute SelectRender/Logic/Game.
C2 sprite-only delta verified to exact hash in cpu.py."""
from cpu import *
fixtures=[
(11622,1,15,140,"50a0191356a6591e050100005c250300e04e00000051e00100012caaf40f40010001e0c0e0c0c0c0e0c0e0000000001f010101ffff070fff1f070f071f3e0000010000080002004a002c00000101007c00e000020000000100e9af0800000000fbf6ff1e02fc0404fc00000000008c000103000040000000000056f119f267f0","50a0191356a6591e040100005c250302e14e00000027e10100012caaf40f4001000100c0e0c0c0c0e0c0e0000000001f010101ffff070fff1f070f071f3e0000010100080102024a602c2c000001017c81e000020000010100e9af080000003097f6ff1e02fc0404fc00000100008c000103000040000000000056f104f360f0"),
(17853,0,11,140,"70a0000770aa003c0c020000072c0102bf08070000d8bf010b061e6bf50b06012908e0c0e0c0c0010305060000000000000000f00f070f0f0f070f071f3e00000100001c2f00001e492c2c010901007a5f80760000000101003fd70801000000def8ff1e020000072c080b0100008c000103001d40000000000056f163f167f0","70a0000770aa003c0c010000062c0202c0080700001bc0010b061e6bf50b0601290800c0e0c0c0010305060000000000000000f00f070f0f0f070f071f3e00000101001c30020000492c2c00090100755f00760000000101003fd70801000030def8ff1e020000062c080b0000008c000103001d40000000000056f104f360f0")]
def state(r):
    return dict(girl=[at(r,k) for k in ('GirlX','GirlY','XFrac','YFrac')],monster=[[at(r,'MonsterX',i),at(r,'MonsterY',i),at(r,'HP',i),at(r,'ChaseDir',i),at(r,'SpeedAcc',i)] for i in range(2)],door=[[at(r,'DoorOpen',i),at(r,'DoorTimer',i)] for i in range(2)],tick=at(r,'Tick'),dead=at(r,'Dead'),walk=at(r,'Walk'),aim=at(r,'Aim'),time=[at(r,'MinBin'),at(r,'SecBin')])
out=[]
original=rom[0]
for frame,actor,joy,fire,p,q in fixtures:
    expected=bytes.fromhex(q);p=bytes.fromhex(p);trials=[]
    for name,b in (('C1',original),('C2',bytes(c2[:4096]))):
        rom[0]=b;m=M();m.m[128:256]=p;m.m[0x282]=0xff;m.m[0x280]=(joy<<4)|15;m.m[12]=fire
        m.phase('SelectRender',3,'AfterLogic',0);snap,cyc=step(m);r=bytes(m.m[128:256])
        contact=snap['Contact'];lethal=[i for i in (0,1) if at(contact,'HP',i) and abs(at(contact,'GirlX')-at(contact,'MonsterX',i))<8 and abs(at(contact,'GirlY')-at(contact,'MonsterY',i))<12]
        trials.append(dict(rom=name,match_native_persistent_subset=state(r)==state(expected),before_move=state(snap['MoveGirl']),after_move_before_monster=state(snap['MonsterStep']),after_monster_before_door=state(snap['DoorTouch']),at_contact=state(contact),after=state(r),expected=state(expected),lethal=lethal,projected_gap=gap(contact,actor,b),contact_ram=contact.hex()))
    rom[0]=original;out.append(dict(frame=frame,actor=actor,joy=joy,fire=fire,trials=trials))
Path('evidence/native-contact-replay.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
assert all(t['match_native_persistent_subset'] and x['actor'] in t['lethal'] for x in out for t in x['trials']),out
