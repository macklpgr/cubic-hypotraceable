"""Check the finite pieces, order intervals, and the two external templates."""

import json, lzma
from itertools import combinations, product
import build
from verify import need, bipartition, exact_girth


def distance(A, x, y, avoid=set()):
    q = [x]
    D = {x: 0}
    for v in q:
        if v == y:
            return D[y]
        for w in A[v] - avoid - D.keys():
            q.append(w)
            D[w] = D[v] + 1
    return 1000


def piece(k, c):
    E = c["edges"]
    P = sum(c["ports"], [])
    V = set(range((len(E) * 2 + 4) // 3))
    need(
        len(V) == {"odd9": 68, "odd11": 162}.get(k, int(k) if k.isdigit() else -1),
        "piece order",
    )
    A = build.graph(E)
    need(len(set(tuple(sorted(e)) for e in E)) == len(E) and set(A) == V, "edges")
    need(
        set(P) <= V
        and list(map(len, c["ports"])) == [2, 2]
        and len(set(P)) == 4
        and all(len(A[x]) == 3 - (x in P) and x not in A[x] for x in V),
        "degrees",
    )
    C = bipartition(A, V, P[0])
    need([C[x] for x in P] == [0, 0, 1, 1], "sides")
    g = (
        4
        if k == "4"
        else 6 if len(V) < 28 else 8 if len(V) < 68 else 10 if len(V) < 124 else 12
    )
    exact_girth(A, g)
    D = [distance(A, x, y) for x, y in combinations(P, 2)]
    if k == "36":
        need(min(D) >= 2 and min(D[1:5]) >= 5, "seven")
    elif k in ("odd9", "odd11"):
        need(D[1] == min(D) == g - 5, "odd")
    elif k in ("30", "70", "126"):
        need(min(D) >= min(5, g - 5) and min(D[1], D[4]) >= g - 1, "short")
        need(min(D[0], D[5]) >= min(g - 4, 6), "same colour")
    elif g >= 8:
        need(min(D) >= g - 3, "wide")
    if g == 6 and k in ("14", "16", "18"):
        need(min(D) >= (3 if k == "14" else 2), "six")
    R = set()
    for paths in c["routes"]:
        X = sum(paths, [])
        K = frozenset((p[0], p[-1]) for p in paths)
        need(
            len(X) == len(set(X))
            and set(X) <= V
            and all(
                len(p) >= 2 and all(y in A[x] for x, y in zip(p, p[1:])) for p in paths
            ),
            "route edges",
        )
        missing = V - set(X)
        if missing:
            (v,) = missing
            need(
                len(paths) == 1 and set(sum(tuple(K), ())) == set(c["ports"][1 - C[v]]),
                "deletion",
            )
            R.add(("z", v))
        elif len(paths) == 1:
            x, y = next(iter(K))
            need(x in P and y in P and C[x] != C[y], "single")
            R.add(("s", frozenset((x, y))))
        else:
            need(len(paths) == 2 and set(sum(tuple(K), ())) == set(P), "two")
            R.add(("t", frozenset(map(frozenset, K))))
    need(
        all(("z", x) in R for x in V)
        and sum(t == "s" for t, x in R) == 4
        and sum(t == "t" for t, x in R) >= 2,
        "richness",
    )
    if k in ("14", "28", "68", "124"):
        need(("t", frozenset(map(frozenset, c["ports"]))) in R, "growth pairing")
    return len(R)


def layout(mode, middle):
    H, _, _ = build.assemble(mode, build.spec(mode, 4, middle))
    A = build.graph(H["edges"])
    bags = [
        bag
        for U, W, S, P in H["parts"]
        for bag in U[2] + W[2] + ([S] if middle != 2 else [])
    ]
    B = set().union(*bags)
    cycles = []
    R = set(A) - B
    if mode == "six":
        index = {x: i for i, x in enumerate(sorted(R))}
        exact_girth([{index[y] for y in A[v] & R} for v in sorted(R)], 6)
        R.clear()
    while R:
        start = min(R)
        q = [start]
        R.remove(start)
        for v in q:
            for y in A[v] & R:
                q.append(y)
                R.remove(y)
        excess = sum(len(A[v] - B) for v in q) // 2 - len(q) + 1
        if excess:
            need(excess == 1, "multiple cycles")
            C = set(q)
            while any(len(A[x] & C) < 2 for x in C):
                C = {x for x in C if len(A[x] & C) >= 2}
            cycles.append(len(C))
    D = []
    for bag in bags:
        X = [next(iter(A[v] - B)) for v in bag]
        D.append(tuple(distance(A, x, y, B) + 2 for x, y in combinations(X, 2)))
    print(
        mode,
        "outside cycles",
        cycles if mode != "six" else "girth 6",
        "return lengths (01,02,03,12,13,23; ∞=1002)",
        sorted(set(D)),
    )
    if mode == "short":
        need(cycles == [40], "short outside")
        need(all(min(d) >= 4 and min(d[2:4]) >= 5 for d in D), "short returns")
        need(all(min(d[0], d[2], d[3], d[5]) >= 5 for d in D), "nonrow returns")
        need(
            all(d[1] == d[4] == (5 if i % 3 == 2 else 4) for i, d in enumerate(D)),
            "row returns",
        )
        need(all(min(d[0], d[2], d[3], d[5]) >= 23 for d in D[2::3]), "short middle")
    if mode == "three":
        need(cycles == [20, 20] and all(min(d) >= 5 for d in D), "bipartite outside")
        need(
            all(
                min(d[2:4]) >= 7 and min(d[0], d[5]) >= 8
                for i, d in enumerate(D)
                if i % 7 not in (2, 5)
            ),
            "narrow seats",
        )
    if mode == "four":
        need(not cycles and all(min(d) >= 5 for d in D), "large outside")
    if mode == "six":
        need(all(min(d) >= 5 for d in D), "small outside")


def orders(data):
    for g, slots, twos, start, base in [
        (6, 10, 10, 310, 14),
        (8, 15, 15, 480, 28),
        (8, 35, 25, 1100, 28),
        (9, 14, 14, 1080, 68),
        (10, 15, 15, 1080, 68),
        (10, 35, 25, 2500, 68),
        (11, 14, 5, 1958, 124),
        (12, 15, 5, 1920, 124),
        (12, 35, 25, 4460, 124),
    ]:
        choices = {
            14: [14, 16, 18],
            28: [28, 30, 32, 34],
            68: [68, 70, 76, 78, 88, 90, 94],
            124: [124, 126, 160, 166, 178, 180, 184, 188, 190, 196, 202, 208],
        }[base]
        for k in choices:
            need(str(k) in data, "catalogue")
        outside = 170 if g == 6 else 120 if slots == 35 else 60
        odd = len(data["odd" + str(g)]["routes"]) - 7 if g % 2 else 0
        need(outside + slots * base + odd == start, "initial order")
        S = {start}
        for i in range(slots - 1):  # reserve a fixed wide slot for growth
            S = {s + k - base for s in S for k in choices if i < twos or k != base + 2}
        t = next(n for n in sorted(S) if set(range(n, n + base - 2, 2)) <= S)
        print(
            g,
            start,
            "early",
            sorted(n for n in S if n < t),
            "all from",
            t,
            "step",
            base - 2,
        )
        if base == 124 and twos == 5:
            need(set(range(start, start + 12, 2)) <= S, "early")
        need(t == start + (36 if base == 124 and twos == 5 else 0), "threshold")


def core():
    M, E, P = build.pattern("four")
    missing = []
    for d in range(18):
        (t,) = build.requests("four", d)
        Fs = build.plans("four", d, tuple(t))
        if not any(len(build.component(set(f), t[0])) == 17 for f in Fs):
            missing.append(d)
    need(missing == [14, 17], "unexpanded puncture")
    closes = set(map(tuple, P))
    marks = set(M) | {(14, 17)}
    Fs = build.plans("four", None, tuple(sorted(sum(P, []))))
    need(
        len(Fs) == 20
        and all(
            len(build.component(set(f) | closes | marks, P[0][0])) < 18 for f in Fs
        ),
        "augmented projection",
    )
    print(
        "unexpanded failures",
        missing,
        "all five marks disconnected on",
        len(Fs),
        "four-end choices",
    )


if __name__ == "__main__":
    core()
    with lzma.open(build.ROOT / "catalogue.json.xz", "rt") as f:
        build.catalog = json.load(f)
    total = sum(piece(k, c) for k, c in build.catalog.items())
    need(len(build.catalog) == 30 and total == 3316, "catalogue coverage")
    print(len(build.catalog), "pieces", total, "routes")
    for m, s in [("short", 4), ("three", 4), ("four", 2), ("six", 2)]:
        layout(m, s)
    orders(build.catalog)
