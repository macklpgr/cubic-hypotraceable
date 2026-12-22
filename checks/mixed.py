"""Exercise the two deletion constructions and the mixed arrangements.

Use an actual puncture of a four-piece assembly from the supplement.
Check the spanning paths as edge sets, separately from the stitching.
"""

from pathlib import Path
from collections import Counter
from itertools import product
import json, lzma, sys
import build, verify
from verify import need
from build import edge

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "supplement"))
import replay, verify_cycles


def puncture(builder, k):
    E, L, C, _ = replay.base([str(k)] * 4)
    verify_cycles.obstruction(E, L)
    x, y = (replay.f.trees.index(s) for s in ("C00", "C01"))
    M = {v: builder.alloc() for v in range(len(L)) if v not in (x, y)}

    def keep(G):
        return {edge(M[a], M[b]) for a, b in G if a in M and b in M}

    A = build.graph(E)
    P = [[M[t] for t in sorted(A[v] - {x, y})] for v in (x, y)]
    B = build.Box(M.values(), keep(E), P)
    for d, F in enumerate(C):
        need(F <= E and replay.f.circuit(len(L), F, d), "input cycle")
        S = keep(F)
        ends = frozenset(
            v for v, n in Counter(t for e in S for t in e).items() if n == 1
        )
        if d in (x, y):
            need(ends == set(P[int(d == x)]), "side")
        else:
            need(len(ends) == (2 if edge(x, y) in F else 4), "through")
        B.R[M.get(d)][ends] = [S]
    return B


def stitch(blocks, i, d):
    X, U, V, W, Z = blocks[i:] + blocks[:i]
    (K,) = X.R[d]
    F = set(X.join(d, K)[0])

    def cap(A, side):
        F.update(A.join(None, A.P[side])[0])

    def pair(A, B):
        F.update(edge(a, b) for a, b in zip(A.P[1], B.P[0]))

    def open_at(v):
        F.remove(min(e for e in F if v in e))

    if len(K) == 2:
        for A, B in ((U, V), (W, Z)):
            cap(A, 1)
            cap(B, 0)
            pair(A, B)
        for r, A in enumerate([Z, U]):
            (t,) = K & set(X.P[r])
            v = A.P[1 - r][X.P[r].index(t)]
            open_at(v)
            F.add(edge(t, v))
    else:
        cap(Z, 1)
        pair(Z, X)
        pair(X, U)
        cap(U, 0)
        cap(V, 1)
        pair(V, W)
        cap(W, 0)
        a, b = U.P[1][0], V.P[0][0]
        open_at(a)
        open_at(b)
        F.add(edge(a, b))
    return len(K) // 2, F


def run(g):
    k = {8: 28, 9: 68, 11: 124}[g]
    b = build.Builder()
    if g % 2:
        cfg = build.spec("short", k)[:4]
        cfg[0][0][0] = "odd" + str(g)
        blocks = [b.block("short", c) for c in cfg] + [puncture(b, k)]
    else:
        blocks = [b.block("three", c) for c in build.spec("three", k)[:4]]
        blocks.append(b.block("four", build.spec("four", k, 2)[0]))
    E = set().union(*(X.E for X in blocks))
    for X, Y in zip(blocks, blocks[1:] + blocks[:1]):
        E.update(edge(a, t) for a, t in zip(X.P[1], Y.P[0]))
    n = b.n
    A = build.graph(E)
    R = set(range(n))
    # The special 11-piece has 162 vertices in place of 124.
    surplus = 38 if g == 11 else 0
    need(n == (16 * k + 58 + surplus if g % 2 else 36 * k + 118), "accounting")
    need(set(A) == R and all(len(a) == 3 for a in A.values()), "cubic")
    verify.exact_girth(A, g)
    if g == 8:
        verify.bipartition(A, R)
        verify.decomposition(A, b.witness)
    cases = Counter()
    for i, X in enumerate(blocks):
        for d in X.V:
            t, F = stitch(blocks, i, d)
            cases[t] += 1
            G = build.graph(F)
            need(
                F <= E
                and len(F) == n - 2
                and set(G) == R - {d}
                and max(map(len, G.values())) == 2
                and verify.linked(G, R - {d}),
                "deletion path",
            )
    need(sum(cases.values()) == n, "missing deletion")
    print(
        "Mixed graph",
        n,
        "girth",
        g,
        "single and double through covers",
        cases[1],
        cases[2],
    )
    return cases[2]


if __name__ == "__main__":
    with lzma.open(build.ROOT / "catalogue.json.xz", "rt") as f:
        build.catalog = json.load(f)
    need(sum(run(g) for g in (8, 9, 11)) > 0, "untested double route")
