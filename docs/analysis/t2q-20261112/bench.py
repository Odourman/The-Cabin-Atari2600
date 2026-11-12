"""Audit conservative owner summaries on actual G1 growth/cut histories."""
import json
import random
import sys

sys.path.insert(0, sys.argv[1])
import input_T2D_bitmap_only_probe as t2d

grid = t2d.Grid('hybrid4x8')
layouts = {
    'rows': lambda x, y: y,
    'columns': lambda x, y: x - 3,
    'tile_4x4': lambda x, y: 4 * min(3, (x-3)*4//20) + min(3, y*4//13),
    'tile_3x5': lambda x, y: 5 * min(2, (x-3)*3//20) + min(4, y*5//13),
    'tile_5x3': lambda x, y: 3 * min(4, (x-3)*5//20) + min(2, y*3//13),
}


def audit(seed, steps, scores):
    rng = random.Random(seed)
    paths = [[], []]
    stale = {name: [0, 0] for name in layouts}
    for _ in range(steps):
        owner = rng.randrange(2)
        choices = list(range(4))
        rng.shuffle(choices)
        changed = any(grid.grow(paths, owner, d) for d in choices)
        if changed:
            cell = paths[owner][-1]
            for name, locate in layouts.items():
                bit = 1 << locate(*cell)
                scores[name]['growth_changed_summary'] += not (stale[name][owner] & bit)
                stale[name][owner] |= bit
        elif paths[owner]:
            cut = rng.randrange(len(paths[owner]))
            cell = paths[owner][cut]
            for name, locate in layouts.items():
                mask = 1 << locate(*cell)
                assert stale[name][owner] & mask
                scores[name]['cuts'] += 1
                scores[name]['direct_lazy'] += not (stale[name][1-owner] & mask)
                scores[name]['direct_exact'] += not any(
                    (1 << locate(*p)) & mask for p in paths[1-owner]
                )
            del paths[owner][cut:]
            if not paths[owner]:
                for pair in stale.values():
                    pair[owner] = 0


def main():
    scores = {name: dict(cuts=0, direct_lazy=0, direct_exact=0, growth_changed_summary=0)
              for name in layouts}
    for seed in range(128):
        audit(seed, 1000, scores)
    output = {}
    for name, counts in scores.items():
        bits = max(layouts[name](*p) for p in grid.eligible) + 1
        output[name] = dict(riots_bytes=2*((bits+7)//8), **counts)
    print(json.dumps(dict(histories=128, events=128000, summaries=output), indent=2))


if __name__ == '__main__':
    main()
