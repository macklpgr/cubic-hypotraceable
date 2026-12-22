"""Reconstruct every graph and ordered port list from Seeds.md."""

from check import data, require
from pathlib import Path
import re


def edge(x, y):
    return tuple(sorted((x, y)))


def compare(k, n, E, vertices=(), cuts=(), extra=(), p=None):
    E = E - set(cuts) | set(extra)
    L = sorted(set(range(n)) - set(vertices))
    idx = {v: i for i, v in enumerate(L)}
    E = {e for e in E if set(e) <= set(L)}
    if p is None:
        P = [x for x in L if sum(x in e for e in E) == 2]
        p = sorted(P, key=lambda v: v % 2)
    v = data[str(k)]
    require({edge(idx[x], idx[y]) for x, y in E} == {edge(*e) for e in v["edges"]}, k)
    require([idx[x] for x in p] == sum(v["ports"], []), k)


def cycle(n):
    return {edge(i, (i + 1) % n) for i in range(n)}


def lcf(d, r):
    n = len(d) * r
    return cycle(n) | {edge(i, (i + j) % n) for i, j in enumerate(d * r)}


H = lcf([-33, -27, 27, -21, -13, 13, 19, 29, -29, 33, 21, -19, -13, 13], 5)
T = lcf(
    [17, 27, -13, -59, -35, 35, -11, 13, -53, 53, -27, 21, 57, 11, -21, -57, 59, -17], 7
)
compare(68, 70, H, (0, 1), p=[2, 44, 37, 69])
compare(70, 70, H, cuts=[(0, 1), (18, 19)], p=[0, 18, 1, 19])
compare("odd9", 70, H, (0, 59), extra=[(37, 58)], p=[60, 38, 1, 69])
compare(124, 126, T, (0, 1), p=[2, 28, 17, 125])
compare(126, 126, T, cuts=[(0, 1), (6, 7)], p=[0, 6, 1, 7])
found = set()
for line in (
    Path(__file__).with_name("Seeds.md").read_text(encoding="utf8").splitlines()
):
    if not re.match(r"^\| \d+ \| \d+ \| \d+,", line):
        continue
    k, n, u, d = line.strip("|").split("|")
    k, n = int(k), int(n)
    d = list(map(int, d.split(",")))
    E = cycle(n) | {edge(2 * i, (2 * i + d[i % len(d)]) % n) for i in range(n // 2)}
    compare(k, n, E, map(int, u.split(",")))
    found.add(str(k))
    if n == 162:
        compare("odd11", n, E, cuts=[(0, 1), (18, 19)], p=[0, 18, 19, 1])
require(
    found | {"68", "70", "odd9", "124", "126", "odd11"} == set(data), "seed coverage"
)
print("Reconstructed all 21 edge sets and port lists")
