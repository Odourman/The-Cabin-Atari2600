"""T2X: exhaustive 12-cell grouped bitmap clearing oracle; host only."""
import json
from itertools import combinations
def bits(cells):
    return sum(1 << c for c in cells)
def run():
    tested = failures = 0
    example = None
    cells = set(range(12))
    for na in range(1, 7):
        for nb in range(1, 7):
            for a in combinations(range(12), na):
                for b in combinations(sorted(cells-set(a)), nb):
                    original = bits(a) | bits(b)
                    for cut in range(na):
                        expected = bits(a[:cut]) | bits(b)
                        touched = {c//4 for c in a[cut:]}
                        blind = original
                        for g in touched:
                            blind &= ~(15 << (4*g))
                        repaired = blind
                        for g in touched:
                            repaired |= expected & (15 << (4*g))
                        assert repaired == expected
                        tested += 1
                        if blind != expected:
                            failures += 1
                            if example is None:
                                example = dict(a=a,b=b,cut=cut,expected=expected,blind=blind)
    return dict(tested=tested,blind_clear_failures=failures,
                first_counterexample=example,
                status="PASS rebuild from authoritative paths; FAIL blind group clear",
                limitation="Disjoint cell subsets, not T1B legal geometry; no 6502 timing")
if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
