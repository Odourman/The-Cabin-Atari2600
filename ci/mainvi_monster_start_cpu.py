#!/usr/bin/env python3
"""CPU-only deterministic boot-timer regression on actual compiled bank 0.
No Stella, display, TIA, or gameplay interaction is tested by this script.
"""
from pathlib import Path
import re,json
from py65.devices.mpu6502 import MPU

root=Path("experiments/alpha1-two-monsters")
syms={}
for line in (root/"build/bank0.sym").read_text().splitlines():
    m=re.match(r"^(\w+)\s+([0-9a-fA-F]{4})",line)
    if m: syms[m.group(1)]=int(m.group(2),16)
bank=(root/"build/bank0.bin").read_bytes()
assert len(bank)==4096
start=syms["InitCombat"]
assert syms["DoorTimer"]==0xA9 and syms["HP"]==0xA5 and syms["DoorOpen"]==0xAB
seen_first=set()
seen_second=set()
cases=[]
for difficulty in (0,0x40):
    for seed in range(1,256):
        cpu=MPU()
        cpu.memory[0xF000:0x10000]=bank
        cpu.memory[syms["Rand"]]=seed
        cpu.memory[0x282]=difficulty
        cpu.sp=0xFF
        cpu.stPushWord(0x01FF)
        cpu.pc=start
        for i in range(30000):
            cpu.step()
            if cpu.pc==0x0200:break
        else:raise AssertionError(("InitCombat did not return",difficulty,seed))
        timers=(cpu.memory[syms["DoorTimer"]],cpu.memory[syms["DoorTimer"]+1])
        assert timers.count(4)==1,("first timer",difficulty,seed,timers)
        first=timers.index(4)
        second=timers[1-first]
        assert 19<=second<=37,("second timer",difficulty,seed,timers)
        assert cpu.memory[syms["HP"]]==cpu.memory[syms["HP"]+1]==0,("HP during init",seed)
        assert cpu.memory[syms["DoorOpen"]]==cpu.memory[syms["DoorOpen"]+1]==0
        seen_first.add(first)
        seen_second.add(second)
        cases.append((difficulty,seed,first,second))
assert seen_first=={0,1},seen_first
assert len(seen_second)>=12,seen_second
report={
 "status":"PASS",
 "test_type":"actual 6502 bank0 InitCombat executed in py65, NOT Stella",
 "cases":len(cases),
 "difficulty_modes":["normal (B)","expert (A)"],
 "seed_range":[1,255],
 "first_door_indices":sorted(seen_first),
 "first_timer_ticks":4,
 "first_expected_ntsc_frames":64,
 "second_timer_ticks_observed":sorted(seen_second),
 "second_expected_ntsc_frame_bounds":[304,592],
 "tick_frames":16,
 "normal_respawn_wait_routines":"unchanged in source"
}
out=Path("ci/mainvi-monster-start")
out.mkdir(parents=True,exist_ok=True)
(out/"cpu_initialization_report.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,indent=2))
