"""Construct explicit cubic hypotraceable witnesses. Standard library only."""

from pathlib import Path
from itertools import combinations, product
from functools import lru_cache
import json, lzma, sys

ROOT = Path(__file__).resolve().parent


def edge(x, y):
    return (min(x, y), max(x, y))


def path_edges(p):
    return {edge(x, y) for x, y in zip(p, p[1:])}


def graph(E):
    a = {}
    for x, y in E:
        a.setdefault(x, set()).add(y)
        a.setdefault(y, set()).add(x)
    return a


def trace(E, s):
    a = graph(E)
    p = [s]
    while a[p[-1]]:
        x = p[-1]
        (y,) = a[x]
        a[y].remove(x)
        p.append(y)
    assert len(p) == len(E) + 1
    return p


class Box:
    """V, E, 2-by-2 ports, and available route dictionaries for each deletion."""

    def __init__(self, V, E, P):
        self.V, self.E, self.P = set(V), set(E), P
        self.R = {d: {} for d in [None] + sorted(self.V)}

    def add(self, d, paths):
        paths = [list(p) for p in paths]
        k = frozenset((v for p in paths for v in [p[0], p[-1]]))
        self.R[d].setdefault(k, []).append(set().union(*(path_edges(p) for p in paths)))

    def join(self, d, ends):
        return self.R[d if d in self.V else None].get(frozenset(ends), [])


class Builder:
    def __init__(self):
        self.n = 0
        self.witness = []

    def alloc(self):
        self.n += 1
        return self.n - 1

    def piece(self, key):
        r = catalog[str(key)]
        v = [self.alloc() for _ in range((len(r["edges"]) * 2 + 4) // 3)]
        ports = [[v[x] for x in side] for side in r["ports"]]
        obj = Box(v, [edge(v[x], v[y]) for x, y in r["edges"]], ports)
        for paths in r["routes"]:
            used = {x for p in paths for x in p}
            miss = set(range(len(v))) - used
            obj.add(v[miss.pop()] if miss else None, [[v[x] for x in p] for p in paths])
        return obj

    def wing(self, mode, keys):
        # A half of the new pole. O and I denote the outer and inner terminals.
        M, E, P = pattern(mode)
        assert len(keys) == len(M)
        marks = set(sum(M, ()))
        bag = [self.piece(k) for k in keys]
        ids = {x: self.alloc() for x in sorted(set(sum(E, ())) - marks)}
        vmap = {v: x for x, v in ids.items()}
        attach = {}
        for (u, v), p in zip(M, bag):
            for x, z, ports in [(u, v, p.P[0]), (v, u, p.P[1])]:
                for j, y in enumerate(
                    sorted(
                        graph(E)[x] - {z},
                        key=(lambda w: w % 2) if mode == "short" else None,
                    )
                ):
                    attach[x, y] = ports[j]
            # Colour by walking from p.P[0][0].
            adj = graph(p.E)
            q = [p.P[0][0]]
            vmap[q[0]] = u
            for a in q:
                for b in adj[a] - vmap.keys():
                    vmap[b] = v if vmap[a] == u else u
                    q.append(b)
        ext = {
            e: edge(attach.get(e, ids.get(e[0])), attach.get(e[::-1], ids.get(e[1])))
            for e in E
            if e not in M
        }
        W = Box(
            vmap,
            set(ext.values()).union(*(p.E for p in bag)),
            [[ids[x] for x in j] for j in P],
        )
        for d in W.R:
            z = vmap.get(d)
            need = requests(mode, z)
            for ends in need:
                for f in plans(mode, z, tuple(ends)):
                    chosen = {ext[e] for e in f if e in ext}
                    active = set().union(*chosen)
                    ok = False
                    for fill in product(*(p.join(d, p.V & active) for p in bag)):
                        A = chosen.union(*fill)
                        if len(ends) == 2:
                            if component(A, ids[ends[0]]) != W.V - {d}:
                                continue
                        else:
                            C = component(A, ids[ends[0]])
                            if ids[ends[1]] in C or C | component(
                                A, ids[ends[1]]
                            ) != W.V - {d}:
                                continue
                        W.R[d].setdefault(frozenset(ids[i] for i in ends), []).append(A)
                        ok = True
                        break
                    if ok:
                        break
                else:
                    raise ValueError((mode, z, ends))
        meta = [sorted(p.V) for p in bag]
        return W, [sorted(W.V), W.P, meta]

    def block(self, mode, config):
        (A, a), (B, b) = [self.wing(mode, keys) for keys in config[:2]]
        s = config[2]
        if s == 2:
            u, v = self.alloc(), self.alloc()
            S = Box([u, v], [edge(u, v)], [[u, u], [v, v]])
            S.add(None, [[u, v]])
            S.add(None, [[u], [v]])
            S.add(u, [[v]])
            S.add(v, [[u]])
        else:
            S = self.piece(s)
        # Colours at outer row 0 are equal in the bipartite version.
        I = [
            [edge(H.P[1][r], S.P[r][i]) for r in range(2)] for i, H in enumerate([A, B])
        ]
        X = Box(
            A.V | B.V | S.V,
            A.E | B.E | S.E | set(sum(I, [])),
            [[A.P[0][r], B.P[0][1 - r]] for r in range(2)],
        )
        for d in X.R:
            # For D damage in the short nonbipartite half use both outer terminals there.
            for K in product(*X.P) if d != None else X.P:
                if d in K:
                    continue
                done = False
                for i, j in product(((0,), (1,), (0, 1)), repeat=2):
                    F = {I[0][r] for r in i} | {I[1][r] for r in j}
                    if d in sum(tuple(F), ()):
                        continue
                    ports = set(sum(tuple(F), ())) | set(K)
                    # K2's two coincident ports have to be treated with multiplicity.
                    if s == 2:
                        if len(i) == len(j) == 2 and d not in S.V:
                            routes = [set()]
                        elif len(i) == len(j) == 1:
                            x, y = S.P[i[0]][0], S.P[j[0]][1]
                            if {x, y} != S.V - {d}:
                                continue
                            routes = [set()] if x == y else [S.E]
                        else:
                            continue
                    else:
                        routes = S.join(d, ports & S.V)
                    for f, g, h in product(
                        A.join(d, ports & A.V), B.join(d, ports & B.V), routes
                    ):
                        T = F | f | g | h
                        if component(T, K[0]) != X.V - {d}:
                            continue
                        X.R[d][frozenset(K)] = [T]
                        done = True
                        break
                    if done:
                        break
                if done and d != None:
                    break
            assert len(X.R[d]) == (1 if d != None else 2), (d, X.P, mode)
        self.witness.append([a, b, sorted(S.V), X.P])
        return X


def pattern(mode):
    if mode == "short":
        P = [[0, 1], [2, 3]]
        edges = [(i, 4 + i % 2) for i in range(4)] + [
            (i, 6 + (i % 2 ^ i // 2)) for i in range(4)
        ]
        return ((6, 7),), sorted(edges + [(4, 5), (6, 7)]), P
    # u_i=i, v_i=i+6, w_i=i+12. w3=c, w4=d.
    E = [(j + i, j + (i + 1) % 6) for j in (0, 6) for i in range(1, 6)]
    E += [(0, 7), (1, 6), (14, 17)] + [
        (j + i, 12 + i) for j in (0, 6) for i in range(6)
    ]
    M = ((0, 7), (1, 6), (3, 4), (9, 10))
    if mode == "six":
        M = M[:1]
    if mode == "three":
        M = (M[0], M[2], (14, 17))
    # w3, w1 have the same colour. w4, w0 the other.
    return M, sorted(edge(*e) for e in E), [[15, 16], [13, 12]]


def component(E, start):
    a = graph(E)
    q = [start]
    seen = {start}
    for x in q:
        for y in a[x] - seen:
            seen.add(y)
            q.append(y)
    return seen


def requests(mode, z):
    M, E, (o, i) = pattern(mode)
    if z == None:
        return [(o[0], i[1]), (o[1], i[0]), tuple(i)]
    if mode == "short":
        if z >= 6:
            return [(*o, *i)]
        r = z - 4 if z >= 4 else 1 - z % 2
    else:
        r = int(z in {0, 2, 4, 6, 8, 10, 13, 15, 17})
    return [(o[r], i[r])]


@lru_cache(None)
def plans(mode, z, ends):
    M, E, _ = pattern(mode)
    V = set(sum(E, ())) - {z}
    E = [e for e in E if z not in e]
    adj = graph(E)
    free = {x for x in V if len(adj[x]) == 3 - (x in ends)}
    assert all(len(adj[x]) - (x in free) == 2 - (x in ends) for x in V)

    def rec(S, F):
        if not S:
            yield tuple(sorted(set(E) - F))
            return
        x = min(S)
        for y in sorted(adj[x] & S):
            yield from rec(S - {x, y}, F | {edge(x, y)})

    return list(rec(free, set()))


def assemble(mode, spec):
    b = Builder()
    blocks = [b.block(mode, c) for c in spec]
    joins = {}
    for i in range(5):
        # Swap once in the short construction, to get a 40-cycle.
        for r in range(2):
            x = blocks[i].P[1][r]
            y = blocks[(i + 1) % 5].P[0][r ^ (i == 4 and mode == "short")]
            joins[x] = y
            joins[y] = x
    E = sorted(
        set().union(*(p.E for p in blocks), {edge(x, y) for x, y in joins.items()})
    )
    return {"n": b.n, "edges": E, "parts": b.witness}, blocks, joins


def paths(blocks, joins):
    # From the deleted block go in each direction, using both edges of
    # the second seam. Replace one incident edge at the inward port by a leaf path.
    for i, B in enumerate(blocks):
        for d in sorted(B.V):
            (K,) = B.R[d]
            (l,) = set(B.P[0]) & K
            (r,) = set(B.P[1]) & K
            p = trace(B.join(d, K)[0], l)
            for side, t in enumerate((l, r)):
                j = 2 * side - 1
                A = blocks[(i + j) % 5]
                C = blocks[(i + 2 * j) % 5]
                u = joins[t]
                a, b = A.P[side]
                w = trace(A.join(None, [a, b])[0], a)
                k = w.index(u)
                tail = w[k:] + trace(C.join(None, C.P[1 - side])[0], joins[b]) + w[:k]
                p = tail[::-1] + p if side == 0 else p + tail
            yield d, p


def spec(mode, k, s=None):
    return [
        [[k] * len(pattern(mode)[0]), [k] * len(pattern(mode)[0]), s or k]
        for i in range(5)
    ]


if __name__ == "__main__":
    import verify

    with lzma.open(ROOT / "catalogue.json.xz", "rt") as f:
        catalog = json.load(f)
    found = False
    for mode, g, k, s in [
        ("six", 4, 4, 2),
        ("six", 6, 14, 2),
        ("short", 8, 28, 28),
        ("short", 9, 68, 68),
        ("short", 10, 68, 68),
        ("short", 11, 124, 124),
        ("short", 12, 124, 124),
        ("three", 8, 28, 28),
        ("three", 10, 68, 68),
        ("three", 12, 124, 124),
        ("four", 8, 28, 2),
    ]:
        config = spec(mode, k, s)
        if g % 2:
            config[0][0][0] = "odd" + str(g)
        n = sum(
            (len(catalog[str(k)]["edges"]) * 2 + 4) // 3 if k != 2 else 2
            for a, b, m in config
            for k in a + b + [m]
        )
        n += 10 * ((8 if mode == "short" else 18) - 2 * len(pattern(mode)[0]))
        key = f"{n}-{g}"
        if len(sys.argv) > 1 and sys.argv[1] != key:
            continue
        found = True
        H, B, J = assemble(mode, config)
        assert H["n"] == n
        out = None
        if len(sys.argv) > 1:
            if len(sys.argv) == 3:
                out = Path(sys.argv[2])
        if out:
            stream = (
                lzma.open(out, "xt", preset=2) if out.suffix == ".xz" else out.open("x")
            )
            with stream as f:
                print(json.dumps(H, separators=(",", ":")), file=f)
                for d, p in paths(B, J):
                    print(d, *p, file=f)
            verify.replay(out, g, mode != "short")
        else:
            verify.check(H, paths(B, J), g, mode != "short")
            sample = ROOT / (key + ".xz")
            if sample.exists():
                from itertools import zip_longest

                with lzma.open(sample, "rt") as f:
                    verify.need(
                        json.loads(next(f)) == json.loads(json.dumps(H)),
                        "stored graph differs",
                    )
                    verify.need(
                        all(
                            a == b for a, b in zip_longest(verify.read(f), paths(B, J))
                        ),
                        "stored paths differ",
                    )
                print(key, "matches the stored certificate")
    if not found:
        raise SystemExit("Unknown example, use build.py [ORDER-GIRTH [FILE]]")
