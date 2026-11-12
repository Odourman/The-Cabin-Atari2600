"""Stress an ordered, variable-length direction stream in provisional G1."""
import itertools
import json
import random
import sys

sys.path.insert(0, sys.argv[1])
import input_T2D_bitmap_only_probe as t2d

GRID = t2d.Grid('hybrid4x8')
DIRS = ((0, 1), (1, 0), (0, -1), (-1, 0))
# 128 - historical 66 - stack 8 - union map 23 - tip/length pairs 4.
POOL_BITS = 27 * 8


def runs(path):
    directions = ((bx-ax, by-ay) for (ax, ay), (bx, by) in zip(path, path[1:]))
    return [(DIRS.index(direction), sum(1 for _ in group))
            for direction, group in itertools.groupby(directions)]


def encode(path, owner):
    output = []
    previous = owner * 2
    for i, (direction, length) in enumerate(runs(path)):
        if i:
            delta = (direction - previous) % 4
            assert delta in (1, 3)
            output.append('1' if delta == 1 else '0')
        else:
            assert direction == previous
        payload = f'{length:b}'
        output.extend(('0' * (len(payload)-1), payload))
        previous = direction
    return ''.join(output)


def decode(bits, length, owner):
    if not length:
        assert not bits
        return []
    path = [GRID.roots[owner]]
    direction = owner * 2
    at = 0
    while at < len(bits):
        if at:
            direction = (direction + (1 if bits[at] == '1' else -1)) % 4
            at += 1
        start = at
        while bits[at] == '0':
            at += 1
        end = at + (at-start) + 1
        dx, dy = DIRS[direction]
        for _ in range(int(bits[at:end], 2)):
            x, y = path[-1]
            path.append((x+dx, y+dy))
        at = end
    assert len(path) == length
    return path


def explore(seed, mode, steps):
    rng = random.Random(seed)
    paths = [[], []]
    best = (-1, None, None)
    over = 0
    grows = cuts = 0
    for step in range(steps):
        owner = rng.randrange(2)
        path = paths[owner]
        directions = list(range(4))
        rng.shuffle(directions)
        if len(path) > 1 and mode != 'random':
            (ax, ay), (bx, by) = path[-2:]
            straight = t2d.D.index((bx-ax, by-ay))
            directions.sort(key=lambda d: (d == straight) if mode == 'turn' else (d != straight))
        if not path:
            directions = [2 if owner == 0 else 3]
        changed = any(GRID.grow(paths, owner, d) for d in directions)
        if changed:
            grows += 1
        elif path:
            del path[rng.randrange(len(path)):]
            cuts += 1
        encoded = [encode(path, i) for i, path in enumerate(paths)]
        assert [decode(data, len(path), i) for i, (data, path) in enumerate(zip(encoded, paths))] == paths
        bits = sum(map(len, encoded))
        over += bits > POOL_BITS
        if bits > best[0]:
            best = (bits, step, [p[:] for p in paths])
    return dict(max_bits=best[0], step=best[1], paths=best[2], over=over, grows=grows, cuts=cuts)


def main():
    results = []
    for mode in ('random', 'turn', 'straight'):
        runs = [explore(seed, mode, 500) for seed in range(128)]
        winner, best = max(enumerate(runs), key=lambda item: item[1]['max_bits'])
        results.append(dict(mode=mode, seed=winner, peak=best,
                            events=128*500, over=sum(r['over'] for r in runs),
                            grows=sum(r['grows'] for r in runs), cuts=sum(r['cuts'] for r in runs)))
    print(json.dumps(dict(pool_bits=POOL_BITS, results=results), indent=2))


if __name__ == '__main__':
    main()
