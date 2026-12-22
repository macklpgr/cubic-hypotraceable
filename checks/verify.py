"""Standalone checker. No construction code, catalogue or third-party package required.
Usage: python3 -B verify.py CERTIFICATE GIRTH [bipartite]
"""

import sys, json, lzma
from functools import lru_cache


def need(x, why):
    if not x:
        raise ValueError(why)


def linked(A, V):
    v = min(V)
    q = [v]
    seen = {v}
    for x in q:
        for y in (A[x] & V) - seen:
            seen.add(y)
            q.append(y)
    return seen == V


def bipartition(A, V, root=None):
    if root is None:
        root = min(V)
    q = [root]
    c = {root: 0}
    for v in q:
        for w in A[v] & V:
            if w not in c:
                c[w] = 1 - c[v]
                q.append(w)
            need(c[w] != c[v], "bipartite")
    need(c.keys() == V and 2 * sum(c.values()) == len(c), "connected and balanced")
    return c


def exact_girth(A, g):
    # Delete each edge in turn. Look for a shortest return of at most g-1 edges.
    best = None
    for x in range(len(A)):
        for y in A[x]:
            if x > y:
                continue
            q = [x]
            dist = {x: 0}
            for v in q:
                if dist[v] >= g - 1:
                    break
                for w in A[v]:
                    if w in dist or (v == x and w == y):
                        continue
                    dist[w] = dist[v] + 1
                    if w == y:
                        need(dist[w] + 1 >= g, ("short cycle", x, y, dist[w] + 1))
                        best = g
                    q.append(w)
                if y in dist:
                    break
    need(best == g, "no cycle of claimed length")


@lru_cache(None)
def obstruction(n, parts, ports, edges):
    # Labels 0..n-1 are ordinary vertices, then two labels per bag.
    # After restoring an edge on each bag pair an intact cover must have
    # degree two everywhere, except its designated terminal endpoints.
    V = set(range(n + 2 * parts))
    mates = [(n + 2 * i, n + 2 * i + 1) for i in range(parts)]
    E = edges + tuple(mates)
    need(len(set(E)) == len(E) and all(x < y for x, y in E), "bad core")
    adj = [set() for v in V]
    for x, y in E:
        adj[x].add(y)
        adj[y].add(x)
    O, I = ports[:2], ports[2:]
    need(all(len(adj[i]) == 3 - (i in ports) for i in V), "bad degrees on core")

    def test(active):
        # Enumerate complements as perfect matchings on vertices with excess one.
        def dfs(R, cuts):
            if R:
                u = min(R, key=lambda v: len(adj[v] & R))
                for v in adj[u] & R:
                    dfs(R - {u, v}, cuts | {(min(u, v), max(u, v))})
                return
            T = [set() for v in V]
            for x, y in (set(E) - cuts) | set(mates):
                T[x].add(y)
                T[y].add(x)
            # Two crossing paths would be one circuit after closing both pairs.
            if len(active) == 4:
                for x, y in (O, I):
                    T[x].add(y)
                    T[y].add(x)
            need(not linked(T, V), ("forbidden cover", active, cuts))

        dfs(V - (set(ports) - set(active)), set())

    test(ports)
    for j in range(2):
        test([O[j], I[j]])


def crossing(A, V):
    return {(x, y) for x in V for y in A[x] - V}


def inspect(A, H):
    W, (O, I), bags = H
    need(len(W) == len(set(W)) and set(W) <= set(range(len(A))), "wing labels")
    W = set(W)
    P = O + I
    need(len(O) == len(I) == 2 and len(set(P)) == 4 and set(P) <= W, "four terminals")
    need(all(len(A[x] - W) == (x in P) for x in W), "wing boundary")
    plain = W - set().union(*bags)
    need(set(P) <= plain, "internal terminals")
    ids = {x: i for i, x in enumerate(sorted(plain))}
    n = len(ids)
    for j, V in enumerate(bags):
        need(V and len(set(V)) == len(V), "bag vertices")
        V = set(V)
        need(V <= W and not V.intersection(ids), "bag partition")
        c = bipartition(A, V)
        need(sorted(c[x] for x, y in crossing(A, V)) == [0, 0, 1, 1], "balanced ports")
        need(len({x for x, y in crossing(A, V)}) == 4, "distinct ports")
        ids.update({x: n + 2 * j + c[x] for x in V})
    E = tuple(
        sorted(
            tuple(sorted((ids[x], ids[y])))
            for x in W
            for y in A[x] & W
            if x < y
            and not (
                min(ids[x], ids[y]) >= n and (ids[x] - n) // 2 == (ids[y] - n) // 2
            )
        )
    )
    obstruction(n, len(bags), tuple(ids[x] for x in P), E)
    return W, O, I


def decomposition(A, parts):
    need(len(parts) == 5, "five modules")
    seen = set()
    for j, (a, b, S, X) in enumerate(parts):
        U, O, I = inspect(A, a)
        W, P, J = inspect(A, b)
        need(
            S and set(S) <= set(range(len(A))) and len(set(S)) == len(S),
            "middle labels",
        )
        S = set(S)
        need(not (U & W or (U | W) & S or (U | W | S) & seen), "module partition")
        seen.update(U | W | S)
        c = bipartition(A, S)
        joins = crossing(A, S)
        need(len(joins) == 4 and {y for x, y in joins} == set(I + J), "middle boundary")
        f = {y: c[x] for x, y in joins}
        need(f[I[0]] == f[J[0]] != f[I[1]] == f[J[1]], "middle colours")
        need(X == [[O[0], P[1]], [O[1], P[0]]], "outer ports")
        nxt = parts[(j + 1) % 5][-1][0]
        need(
            all(len(A[x] & set(nxt)) == 1 for x in X[1])
            and all(len(A[y] & set(X[1])) == 1 for y in nxt),
            "joins",
        )
    need(seen == set(range(len(A))), "full partition")


def check(H, paths, g, bip=False):
    n = H["n"]
    V = set(range(n))
    need(type(n) is int and n > 0 and n % 2 == 0 and g >= 4, "order and target")
    A = [set() for x in V]
    for x, y in H["edges"]:
        need(
            type(x) is int
            and type(y) is int
            and x in V
            and y in V
            and x != y
            and y not in A[x],
            "simple",
        )
        A[x].add(y)
        A[y].add(x)
    need(all(len(t) == 3 for t in A), "cubic")
    if bip:
        bipartition(A, V)
    exact_girth(A, g)
    decomposition(A, H["parts"])
    D = set()
    for d, p in paths:
        need(
            d in V and d not in D and len(p) == n - 1 and set(p) == V - {d},
            "spanning after deletion",
        )
        need(all(y in A[x] for x, y in zip(p, p[1:])), ("missing edge", d))
        D.add(d)
    need(D == V, "incomplete deletion certificate")
    print(
        "verified",
        n,
        "vertices, girth",
        str(g) + (" bipartite" if bip else ""),
        "five obstructions and",
        len(D),
        "deletion paths",
        flush=True,
    )


def read(f):
    for line in f:
        d, *p = map(int, line.split())
        yield d, p


def replay(filename, g, bip):
    opener = lzma.open if str(filename).endswith(".xz") else open
    with opener(filename, "rt") as f:
        check(json.loads(next(f)), read(f), g, bip)


if __name__ == "__main__":
    need(
        len(sys.argv) == 3 or (len(sys.argv) == 4 and sys.argv[3] == "bipartite"),
        "arguments",
    )
    replay(sys.argv[1], int(sys.argv[2]), len(sys.argv) == 4)
