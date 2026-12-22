"""Enumerate external degree choices and fill them from the finite catalogue."""

from functools import lru_cache
from itertools import product

catalog = {}


def assemble():
    A = []
    for h in (0, 1):
        A.append(("C%d0" % h, "C%d1" % h, None))
        for r, c in product(range(2), repeat=2):
            l = "L%d%d%d" % (h, r, c)
            A.extend(
                [
                    ("C%d%d" % (h, r), l, None),
                    ("D%d" % h, l, r ^ c),
                    ("B%d" % c, l, r ^ (h * c)),
                ]
            )
    return A


A = assemble()


def sig(h, deleted):
    es = A[h * 13 : (h + 1) * 13]
    av = {u for x, y, _ in es for u in [x, y]} - {deleted, "B0", "B1"}
    for bits in product([0, 1], repeat=13):
        if any(e and deleted in [x, y] for e, (x, y, t) in zip(bits, es)):
            continue
        if any(
            sum(e for e, (x, y, t) in zip(bits, es) if v in [x, y]) != 2
            for v in av
            if v[0] in "CL"
        ):
            continue
        yield (
            "".join(map(str, bits)),
            [(x, y, t) for b, (x, y, t) in zip(bits, es) if b],
        )


def options(deleted=None, damaged=None, color=None):
    vertices = {u for x, y, z in A for u in (x, y)} - {deleted}
    for (a, F), (b, G) in product(sig(0, deleted), sig(1, deleted)):
        H = F + G
        d = {
            x: [sum(1 for v, w, t in H if v == x and t == s) for s in [0, 1]]
            for x in ("B0", "B1", "D0", "D1")
        }
        if any(
            (
                (d[x] != ([0, 2] if color == 0 else [2, 0]))
                if x == damaged
                else (d[x] not in ([1, 1], [2, 2]))
            )
            for x in d
        ):
            continue
        S = {next(iter(vertices))}
        for _ in vertices:
            for x, y, t in H:
                if x in S or y in S:
                    S.update((x, y))
        if S == vertices:
            yield (sum(sum(v) for v in d.values()), a, b, d)


pieces = ("D0", "D1", "B0", "B1")
trees = sorted({v for a, b, _ in A for v in (a, b)} - set(pieces))


def pair(a, b):
    return (a, b) if a < b else (b, a)


class Piece:
    def __init__(self, size, ids):
        data = catalog[str(size)]
        self.ports = [[ids[i] for i in row] for row in data["ports"]]
        self.edges = {pair(ids[u], ids[v]) for u, v in data["edges"]}
        self.side = {x: t for t, row in enumerate(self.ports) for x in row}
        while len(self.side) < size:
            for a, b in self.edges:
                if a in self.side:
                    self.side[b] = 1 - self.side[a]
                elif b in self.side:
                    self.side[a] = 1 - self.side[b]
        self.routes = [
            {pair(ids[x], ids[y]) for path in cover for x, y in zip(path, path[1:])}
            for cover in data["routes"]
        ]
        self.idx = {x: i for i, x in enumerate(ids)}

    def cut(self):
        outer = set(sum(self.ports, []))
        return min(
            (x, y) if self.side[x] == 0 else (y, x)
            for x, y in self.edges
            if x not in outer and y not in outer
        )

    def covers(self, d, active):
        if d in self.idx:
            return [self.routes[7 + self.idx[d]]]
        if len(active) == 4:
            return self.routes[4:7]
        i, j = (next(i for i, x in enumerate(row) if x in active) for row in self.ports)
        return [self.routes[2 * i + j]]


@lru_cache(None)
def selected(v, col):
    hits = options(v) if col is None else options(None, v, col)
    _, a, b, _ = min(hits)
    return a + b


def circuit(n, edges, d):
    neighbors = [[] for _ in range(n)]
    for a, b in edges:
        neighbors[a].append(b)
        neighbors[b].append(a)
    if any(len(row) != (0 if i == d else 2) for i, row in enumerate(neighbors)):
        raise ValueError("invalid degrees")
    path = [int(d == 0)]
    prev = -1
    while True:
        u = path[-1]
        a, b = neighbors[u]
        v = b if a == prev else a
        if v == path[0]:
            break
        path.append(v)
        prev = u
    if len(path) == n - 1:
        return path
