"""Inspect one saved deletion path. Omit the vertex for an interactive prompt."""

from argparse import ArgumentParser
from itertools import groupby
from pathlib import Path
from textwrap import wrap
import json, lzma
from verify import need, read

SAMPLES = {480: 8, 1100: 8, 1958: 11, 4460: 12}


def inspect(n, d, full):
    g = SAMPLES[n]
    need(0 <= d < n, "vertex outside the graph")
    with lzma.open(Path(__file__).with_name(f"{n}-{g}.xz"), "rt") as f:
        H = json.loads(next(f))
        p = next(p for v, p in read(f) if v == d)
    E = {frozenset(e) for e in H["edges"]}
    need(len(p) == n - 1 and set(p) == set(range(n)) - {d}, "spanning")
    need(all(frozenset(e) in E for e in zip(p, p[1:])), "bad path")
    part = {v: i for i, (A, B, S, _) in enumerate(H["parts"]) for v in A[0] + B[0] + S}
    print(f"\nOrder {n}   Girth {g}   Delete {d} in X{part[d]}")
    print("Checked", len(p), "distinct vertices and", len(p) - 1, "edges")
    print("   ".join("X" + str(i) for i, _ in groupby(p, key=part.get)))
    print("\nBlock    Start     End    Vertices")
    for i, run in groupby(p, key=part.get):
        row = list(run)
        print(f"X{i}       {row[0]:5}   {row[-1]:5}     {len(row):5}")
    if full:
        print("\n" + "\n".join(wrap(" ".join(map(str, p)), width=78)))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("order", type=int, choices=SAMPLES)
    parser.add_argument("vertex", nargs="?", type=int)
    parser.add_argument(
        "--summary", action="store_true", help="show only the block visits"
    )
    args = parser.parse_args()
    if args.vertex is not None:
        inspect(args.order, args.vertex, not args.summary)
    else:
        while True:
            try:
                s = input(
                    f"\nDelete a vertex (0 to {args.order-1}, return to quit)  "
                ).strip()
            except EOFError:
                break
            if not s:
                break
            if s.isdecimal() and int(s) < args.order:
                inspect(args.order, int(s), not args.summary)
