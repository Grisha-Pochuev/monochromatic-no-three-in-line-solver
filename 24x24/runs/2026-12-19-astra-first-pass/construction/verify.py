#!/usr/bin/env python3
"""Check witness coordinates and optional rational bounds; Python standard library."""
from argparse import ArgumentParser
from collections import defaultdict
from itertools import combinations
from math import comb, gcd
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
NAMES = ("flammen19-crop-36.txt", "flammen18-rotated-36.txt", "stochastic-36.txt")
REF = ("published36.txt", "flammen36.txt", "flammen18-36.txt", "multi-series.36.12.txt")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(points, name):
    require(len(points) == len(set(points)) == 36, f"{name}: not 36 distinct cells")
    require(all(type(x) is int and type(y) is int and 0 <= x < 24 and 0 <= y < 24
                and (x + y) % 2 == 0 for x, y in points), f"{name}: out-of-board or wrong colour")
    for (x, y), (a, b), (u, v) in combinations(points, 3):
        require((a - x) * (v - y) != (u - x) * (b - y), f"{name}: collinear triple")
    print(f"{name}: {len(points)} cells, {comb(len(points), 3)} triple determinants passed")
    return set(points)


def orient(P, k):
    out = set()
    for x, y in P:
        if k & 1:
            x, y = y, x
        if k & 2:
            x, y = 23 - x, 23 - y
        if k & 4:
            x = 23 - x
        out.add((x, y))
    return out


def overlap(P, Q):
    return max(len(P & orient(Q, k)) for k in range(8))


def line_index(points):
    L = defaultdict(set)
    for i, (x, y) in enumerate(points):
        for j, (u, v) in enumerate(points[:i]):
            a, b = y - v, u - x
            g = gcd(a, b)
            a, b = a // g, b // g
            if a < 0 or a == 0 and b < 0:
                a, b = -a, -b
            L[a, b, a * x + b * y].update((i, j))
    return sorted(sorted(p) for p in L.values() if len(p) >= 3)


def certificates(S):
    records = json.loads((ROOT / "mix-two-certificates.json").read_text())
    expected = [(i, j, k) for i in range(4) for j in range(i, 4)
                for k in range(4) if i != j or k]
    require(len(records) == len(expected), "wrong certificate coverage")
    for (i, j, k, cert), e in zip(records, expected):
        require((i, j, k) == e, "missing or wrongly ordered union")
        label, d, weights = cert
        require(label == "dual" and type(d) is int and d > 0, "invalid certificate format")
        P = sorted(S[i] | orient(S[j], k))
        L = line_index(P)
        cover = [0] * len(P)
        cost = 0
        for ell, y in weights:
            require(type(ell) is int and 0 <= ell < len(L) and type(y) is int and y >= 0,
                    "bad certificate line index or weight")
            cost += 2 * y
            for u in L[ell]:
                cover[u] += y
        cost += sum(max(0, d - v) for v in cover)
        require(cost < 37 * d, "certificate does not exclude 37")
    print("All 36 restricted two-source unions excluded by exact integer replay.")


def dump(path, S):
    path.write_text("".join(f"{x} {y}\n" for x, y in sorted(S)))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cohen", type=Path, help="external v1.1.0 construction_p0_36.json")
    parser.add_argument("--replay-dir", type=Path, help="optionally materialize replay inputs locally")
    args = parser.parse_args()
    require(args.replay_dir is None or args.cohen is not None, "--replay-dir requires --cohen")
    others = [verify([tuple(map(int, row.split())) for row in (ROOT / "witnesses" / n).read_text().splitlines()], n)
              for n in NAMES]
    require([overlap(others[0], others[1]), overlap(others[0], others[2]),
             overlap(others[1], others[2])] == [12, 9, 8], "unexpected orbit overlaps")
    if args.cohen is not None:
        raw = json.loads(args.cohen.read_text())
        require((raw["n"], raw["parity"], raw["size"]) == (24, 0, 36), "bad external schema")
        cohen = verify([tuple(p) for p in raw["points"]], "Cohen v1.1.0")
        require([overlap(cohen, Q) for Q in others] == [9, 7, 12], "unexpected baseline overlap")
        S = [cohen, *others]
        certificates(S)
        if args.replay_dir is not None:
            args.replay_dir.mkdir(parents=True, exist_ok=True)
            for name, P in zip(REF, S):
                dump(args.replay_dir / name, P)
            for a, deleted in enumerate([(15, 21), (16, 22)], 2):
                require(deleted in cohen and (0, 6) not in cohen, "baseline misses swap input")
                near = (cohen - {deleted}) | {(0, 6)}
                name = f"experiment.36.{a}.txt"
                verify(sorted(near), name)
                dump(args.replay_dir / name, near)
    print("The asserted bound remains 36–37. These checks do not exclude 37 globally.")


if __name__ == "__main__":
    main()
