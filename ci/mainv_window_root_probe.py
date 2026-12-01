#!/usr/bin/env python3
"""MAIN V read-only F6 diagnostic probe (developer evidence, not independent verification).

Requires py65 and the locked, unmodified experimental F6 ROM.
Emulates the whole ROM using the existing simplified RIOT/TIA timing model.
Does NOT render TIA, prove Stella behavior, or modify game ROM/source.
"""
from __future__ import annotations

import argparse
import os
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "experiments" / "alpha1-two-monsters" / "evidence"
sys.path.insert(0, str(EVIDENCE))

import frame_timing as ft  # noqa: E402
from py65.devices.mpu6502 import MPU  # noqa: E402

EXPECTED_SHA256 = "612a906704776487336aba25d6659449930bd87c431c55ce8971dc5f62bc64ab"
ROM = ROOT / "experiments" / "alpha1-two-monsters" / "build" / "TheCabin_NTSC_F6.bin"
BANK2_SYM = ROOT / "experiments" / "alpha1-two-monsters" / "build" / "bank2.sym"
OUTPUT = ROOT / "ci" / "mainv_window_root_probe_results.json"


def symbols(path: Path) -> dict[str, int]:
    found = {}
    for line in path.read_text().splitlines():
        m = re.match(r"^([A-Za-z_]\w*)\s+([0-9a-fA-F]{4})\s", line)
        if m:
            found[m.group(1)] = int(m.group(2), 16)
    return found


def run_case(label: str, frames: int, setup: str, bank2: dict[str, int]):
    m = ft.Machine()
    c = MPU(memory=m)
    rom = ft.rom
    c.pc = rom[0xFFC] | (rom[0xFFD] << 8)
    b0 = ft.syms
    probes = {"TryGrow": bank2["TryGrow"], "VineGrowNow": bank2["VineGrowNow"],
              "VineLogic": bank2["VineLogic"], "RetractStep": bank2["RetractStep"]}
    hits = Counter()
    events = []
    sp_min = 0xFF
    sp_min_pc = None
    stack_collision_samples = []
    last_vsync_count = 0
    frame_count = 0
    started = False
    last_map = None
    changed_map_frames = []
    growth_timer_zero_frames = 0
    max_steps = max(150000, frames * 17000)
    nsteps = 0
    min_intim = 255
    while len(m.vsync_lines) < frames + 1:
        nsteps += 1
        if nsteps > max_steps:
            raise RuntimeError(f"{label}: overrun maximum {max_steps} instructions")
        pc, bank, prev_sp = c.pc, m.bank, c.sp
        if bank == 2:
            for probe, at in probes.items():
                if pc == at:
                    hits[probe] += 1
                    if len(events) < 30:
                        events.append({
                            "probe": probe, "frame": frame_count, "pc": hex(pc),
                            "bank": bank, "remaining_intim": int(m[0x0284]),
                            "grow_timers": [int(m.ram[(b0["GrowTimer"] + i) & 0x7F]) for i in range(2)],
                            "tips": [(int(m.ram[(b0["TipRow"] + i) & 0x7F]),
                                      int(m.ram[(b0["TipCol"] + i) & 0x7F])) for i in range(2)],
                        })
        before_cycles = c.processorCycles
        c.step()
        m.clock += c.processorCycles - before_cycles
        if c.sp < sp_min:
            sp_min, sp_min_pc = c.sp, f"bank={bank}, pc={pc:04X}"
        if c.sp < 0xF7 and len(stack_collision_samples) < 10:
            stack_collision_samples.append({"frame": frame_count, "pc": f"{pc:04X}",
                                             "bank": bank, "sp": f"{c.sp:02X}"})
        if m.pending:
            if any(reg == 2 for reg, _ in m.pending) and not (m.vblank & 2) and (m.clock - 1) % 76 < 3:
                m.late_wsync.append(((m.clock - 1) // 76, (m.clock - 1) % 76, hex(c.pc)))
            m.pending.clear()
        if m.wsync:
            m.wsync = False
            m.clock = -(-m.clock // 76) * 76
        if len(m.vsync_lines) != last_vsync_count:
            last_vsync_count = len(m.vsync_lines)
            frame_count = last_vsync_count - 1
            if not started and last_vsync_count >= 3:
                started = True
                if setup == "forced_growth":
                    for i in range(2):
                        m.ram[(b0["GrowTimer"] + i) & 0x7F] = 1
                elif setup == "two_monsters":
                    for i in range(2):
                        m.ram[(b0["DoorTimer"] + i) & 0x7F] = 1
                    m.ram[b0["Tick"] & 0x7F] = 15
            if started:
                if any(m.ram[(b0["GrowTimer"] + i) & 0x7F] == 0 for i in range(2)):
                    growth_timer_zero_frames += 1
                vine_map = bytes(m.ram[(b0["VineMap"] - 0x80):(b0["VineMap"] - 0x80 + 30)])
                if last_map is not None and vine_map != last_map:
                    changed_map_frames.append(frame_count)
                last_map = vine_map
    lengths = [b - a for a, b in zip(m.vsync_lines, m.vsync_lines[1:])]
    return {
        "case": label, "requested_frames": frames, "steps": nsteps,
        "frame_lines_counts": dict(sorted(Counter(lengths).items())),
        "non_262_frames": [{"frame": i, "lines": v} for i, v in enumerate(lengths) if v != 262][:30],
        "max_frame_lines": max(lengths), "min_frame_lines": min(lengths),
        "trygrow_calls": hits["TryGrow"], "vine_growth_entry_hits": hits["VineGrowNow"],
        "vine_logic_calls": hits["VineLogic"], "retract_step_calls": hits["RetractStep"],
        "frames_with_zero_grow_timer": growth_timer_zero_frames,
        "vine_map_changes_at_frames": changed_map_frames[:60],
        "minimum_stack_pointer": f"{sp_min:02X}", "minimum_stack_pointer_location": sp_min_pc,
        "stack_collision_samples": stack_collision_samples,
        "late_wsync_sample": m.late_wsync[:20], "probe_events_sample": events,
        "scope": "py65 whole-ROM synthetic CPU/RIOT model; NOT Stella/TIA pixel proof"
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=int, default=650)
    args = ap.parse_args()
    data = ROM.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    print("PINNED_ROM_SHA256", sha, flush=True)
    if sha != EXPECTED_SHA256 or len(data) != 16384:
        print("ERROR: mismatching pinned binary; refusing to test a different ROM", file=sys.stderr)
        return 2
    b2 = symbols(BANK2_SYM)
    for required in ("TryGrow", "VineGrowNow", "VineLogic", "RetractStep"):
        if required not in b2:
            raise RuntimeError(f"Missing symbol {required}")
    case_config = [
        ("natural_growth", args.frames, "natural"),
        ("forced_growth_due", 130, "forced_growth"),
        ("both_doors_due", 110, "two_monsters"),
    ]
    report = {"baseline_commit": "bd702a3df828bff3ac3b16b5be7082e71a3ac0c2",
              "candidate_source_commit": os.environ.get("GITHUB_SHA", "local_test_copy"),
              "pinned_rom_sha256": sha, "cases": [], "status": "PARTIAL"}
    for label, frames, setup in case_config:
        print(f"Running {label}: {frames} frames", flush=True)
        try:
            res = run_case(label, frames, setup, b2)
            report["cases"].append(res)
            print(json.dumps({k: res[k] for k in ("case", "frame_lines_counts",
                 "trygrow_calls", "vine_map_changes_at_frames", "minimum_stack_pointer",
                 "stack_collision_samples")}, sort_keys=True), flush=True)
        except Exception as ex:
            report["cases"].append({"case": label, "error": repr(ex)})
            print(f"ERROR {label}: {ex}", file=sys.stderr, flush=True)
    report["status"] = "DEVELOPER_GROWTH_OBSERVED" if (
        all("error" not in item for item in report["cases"])
        and all(item["max_frame_lines"]==262 and item["min_frame_lines"]==262 for item in report["cases"])
        and any(item["trygrow_calls"]>0 and item["vine_map_changes_at_frames"]
                for item in report["cases"])
    ) else "PARTIAL_OR_BLOCKED"
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n")
    print("Wrote", OUTPUT, flush=True)
    return 0 if report["status"] == "DEVELOPER_GROWTH_OBSERVED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
