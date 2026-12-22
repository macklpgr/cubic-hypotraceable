"""Exercise the insertion induction on actual routes, then independently replay
the entire cubic graph. The infinite claim uses the insertion lemma in the paper.
"""

import json, lzma
from itertools import chain
import build, verify


def insert(old, add):
    E = old["edges"]
    G = build.graph(E)
    P = set(sum(old["ports"], []))
    c = verify.bipartition(G, set(G), old["ports"][0][0])
    x, y = next((x, y) for x, y in E if not {x, y} & P)
    if c[x]:
        x, y = y, x
    L = sorted(set(G) - {x, y})
    A = build.graph(add["edges"])
    M = {v: i for i, v in enumerate(L)}
    D = lambda v: v + len(L)
    (a, b), (u, v) = add["ports"]
    seats = {
        x: dict(zip(sorted(G[x] - {y}), (a, b))),
        y: dict(zip(sorted(G[y] - {x}), (u, v))),
    }
    singles = {}
    damaged = {}
    for paths in add["routes"]:
        if len(paths) == 2:
            if {frozenset([p[0], p[-1]]) for p in paths} != set(
                map(frozenset, add["ports"])
            ):
                continue
            subset = singles
        else:
            (p,) = paths
            missing = set(A) - set(p)
            if missing:
                damaged[missing.pop()] = p
                continue
            subset = singles
        for p in paths:
            subset[p[0], p[-1]] = p
        for p in paths:
            subset[p[-1], p[0]] = p[::-1]

    def lift(p, z=None):
        out = []
        i = 0
        while i < len(p):
            w = p[i]
            if w in M:
                out.append(M[w])
                i += 1
                continue
            h = seats[w][p[i - 1]]
            if p[i + 1] in (x, y):
                i += 1
            t = seats[p[i]][p[i + 1]]
            if z is not None:
                q = damaged[z]
                if q[0] != h:
                    q = q[::-1]
                verify.need(q[0] == h and q[-1] == t, "damaged orientation")
            else:
                q = singles[h, t]
            out.extend(map(D, q))
            i += 1
        return out

    edges = [[M[h], M[t]] for h, t in E if h in M and t in M]
    edges += [[D(h), D(t)] for h, t in add["edges"]]
    edges += [[M[h], D(t)] for group in seats.values() for h, t in group.items()]
    routes = []
    for paths in old["routes"]:
        used = set(chain.from_iterable(paths))
        if {x, y} <= used:
            routes.append([lift(p) for p in paths])
        else:
            (w,) = {x, y} - used
            (p,) = paths
            for z, q in damaged.items():
                if (q[0] in (u, v)) == (w == x):
                    routes.append([lift(p, z)])
    verify.need(len(routes) == len(old["routes"]) + len(A) - 2, "route count")
    return dict(
        edges=edges,
        ports=[[M[w] for w in group] for group in old["ports"]],
        routes=routes,
    )


if __name__ == "__main__":
    with lzma.open(build.ROOT / "catalogue.json.xz", "rt") as f:
        build.catalog = json.load(f)
    C = build.catalog
    for mode, g, base, slot, times in [
        ("six", 6, 14, 16, 1),
        ("short", 8, 28, 30, 3),
        ("short", 9, 68, 70, 1),
        ("three", 12, 124, 126, 1),
    ]:
        r = C[str(slot)]
        for _ in range(times):
            r = insert(r, C[str(base)])
        C["grown"] = r
        config = build.spec(mode, base, 2 if mode == "six" else base)
        if g == 9:
            config[0][0][0] = "odd9"
        config[1][0][0] = "grown"
        H, B, J = build.assemble(mode, config)
        verify.need(
            H["n"]
            == {6: 310, 8: 480, 9: 1080, 12: 4460}[g]
            + slot
            - base
            + times * (base - 2),
            "order",
        )
        verify.check(H, build.paths(B, J), g, mode != "short")
