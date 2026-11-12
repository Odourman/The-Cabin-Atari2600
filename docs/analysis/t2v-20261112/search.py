"""Deterministic beam search for longer legal G1 stress fixtures."""
import json
import random
import sys

sys.path.insert(0, sys.argv[1])
import input_T2D_bitmap_only_probe as t2d

grid = t2d.Grid('hybrid4x8')
cells, idx = grid.eligible, grid.index
width = 1800
options = {}
for owner in range(2):
    for cell in (-1, *range(len(cells))):
        x, y = cells[cell] if cell >= 0 else grid.roots[owner]
        choices = []
        for direction, (dx, dy) in enumerate(t2d.D):
            if cell < 0 and direction != (2 if owner == 0 else 3):
                continue
            dest = (x+dx, y+dy) if cell >= 0 else (x, y)
            if not grid.allowed(dest, owner):
                continue
            l, t, r, b = grid.rects[dest]
            guard = ((l,t-t2d.V,r+t2d.H,b+t2d.V),
                     (l-t2d.H,t-t2d.V,r,b+t2d.V),
                     (l-t2d.H,t,r+t2d.H,b+t2d.V),
                     (l-t2d.H,t-t2d.V,r+t2d.H,b))[direction]
            mask = sum(1 << j for j, p in enumerate(cells) if grid.overlap(guard, grid.rects[p]))
            choices.append((idx[dest], mask, direction))
        options[owner, cell] = choices


def search(owners, second_root, seed):
    rng = random.Random(seed)
    paths = ((), (idx[grid.roots[1]],)) if second_root else ((), ())
    history = ((1, 3),) if second_root else ()
    mask = 1 << paths[1][0] if second_root else 0
    frontier = [(mask, paths, history)]
    best = frontier[0]
    expanded = 0
    while frontier:
        new = {}
        for occupancy, paths, history in frontier:
            for owner in owners:
                tip = paths[owner][-1] if paths[owner] else -1
                for dest, guard, direction in options[owner, tip]:
                    if occupancy & guard or occupancy & (1 << dest):
                        continue
                    successor = list(paths)
                    successor[owner] += (dest,)
                    visited = occupancy | (1 << dest)
                    successor = tuple(successor)
                    key = (visited, *(path[-1] if path else -1 for path in successor))
                    if key not in new:
                        new[key] = (visited, successor, history + ((owner, direction),))
        expanded += len(frontier)
        if not new:
            break
        frontier = list(new.values())
        if len(frontier) > width:
            frontier = rng.sample(frontier, width)
        best = frontier[0]
    _, paths, history = best
    replay = [[], []]
    for owner, direction in history:
        assert grid.grow(replay, owner, direction)
    assert replay == [[cells[i] for i in path] for path in paths]
    return dict(owners=owners, second_root=second_root, seed=seed, expanded=expanded,
                lengths=list(map(len, paths)), paths=replay, growth=history)


print(json.dumps(dict(beam_width=width, witnesses=[
    search(owners, second, seed) for owners, second in [((0,), False), ((0,), True), ((0, 1), True)]
    for seed in (0, 1, 2)]), indent=2))
