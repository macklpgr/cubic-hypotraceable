"""Negative controls for the standalone checker and its projection."""

from pathlib import Path
from copy import deepcopy
import json, lzma
from verify import check, obstruction, read, need


def reject(name, fn, expected):
    try:
        fn()
    except ValueError as e:
        need(expected in str(e), (name, str(e)))
        print("rejected", name)
        return
    raise AssertionError(name)


with lzma.open(Path(__file__).with_name("480-8.xz"), "rt") as f:
    H = json.loads(next(f))
    rows = list(read(f))


def bad(f):
    p = deepcopy(H)
    f(p)
    return lambda: check(p, rows, 8)


reject("duplicate edge", bad(lambda p: p["edges"].append(p["edges"][0])), "simple")
reject("wrong girth", lambda: check(H, rows, 9), "short cycle")
reject("missing bag vertex", bad(lambda p: p["parts"][0][0][2][0].pop()), "balanced")
reject("wrong seam", bad(lambda p: p["parts"][0][3].reverse()), "outer ports")
reject("lost deletion", lambda: check(H, rows[:-1], 8), "incomplete deletion")
p = deepcopy(rows)
p[0][1][0] = p[0][1][1]
reject("repeated vertex", lambda: check(H, p, 8), "spanning after deletion")
# C4 with the outer and inner pairs on its opposite edges admits two crossing
# paths. The two paths only become connected once the pairs have been closed.
reject(
    "crossing terminal paths",
    lambda: obstruction(4, 0, (0, 1, 3, 2), ((0, 1), (0, 3), (1, 2), (2, 3))),
    "forbidden cover",
)

reject("wrong bipartition", lambda: check(H, rows, 8, True), "bipartite")
reject(
    "duplicated deletion",
    lambda: check(H, rows + [rows[0]], 8),
    "spanning after deletion",
)
p = deepcopy(rows)
p[0][1][1], p[0][1][2] = p[0][1][2], p[0][1][1]
reject("nonedge in a permutation", lambda: check(H, p, 8), "missing edge")
reject("girth set too low", lambda: check(H, rows, 7), "no cycle")
reject(
    "overlapping bags",
    bad(lambda p: p["parts"][0][0][2].append(p["parts"][0][0][2][0])),
    "bag partition",
)
