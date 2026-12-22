"""Standard-library verification of the finite ingredients, independent of discovery."""

import json
import lzma
from itertools import product
from pathlib import Path


options = {
    10: (68, 70, 76, 78, 88, 90, 94),
    12: (124, 126, 160, 166, 178, 180, 184, 188, 190, 196, 202, 208),
}
start = {9: 284, 10: 284, 11: 600, 12: 562}


def catalogue():
    with lzma.open(
        Path(__file__).resolve().parents[1] / "checks/catalogue.json.xz", "rt"
    ) as f:
        full = json.load(f)
    keys = ["odd9", "odd11"] + [str(n) for sizes in options.values() for n in sizes]
    return {k: full[k] for k in keys}


data = catalogue()


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def graph(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        require(0 <= a < n and 0 <= b < n and a != b and a not in adj[b], (a, b))
        adj[a].add(b)
        adj[b].add(a)
    return adj


def distances(adj, v):
    q = [v]
    d = {v: 0}
    for x in q:
        for y in adj[x]:
            if y not in d:
                d[y] = d[x] + 1
                q.append(y)
    return d


def girth(adj):
    best = len(adj) + 1
    for s in range(len(adj)):
        d = {s: 0}
        parent = {s: -1}
        q = [s]
        for x in q:
            if 2 * d[x] >= best:
                break
            for y in adj[x]:
                if y not in d:
                    parent[y] = x
                    d[y] = d[x] + 1
                    q.append(y)
                elif parent[x] != y:
                    best = min(best, d[x] + d[y] + 1)
    return best


def check_piece(key, g, n):
    r = data[key]
    adj = graph(n, r["edges"])
    (a, b), (c, d) = r["ports"]
    ports = (a, b, c, d)
    V = set(range(n))
    require(len(set(ports)) == 4 and set(ports) <= V, key)
    require(all(len(adj[x]) == 3 - (x in ports) for x in V), key)
    D = distances(adj, a)
    A = {x for x in D if D[x] % 2 == 0}
    require(set(D) == V and 2 * len(A) == n and set(ports) & A == {a, b}, key)
    require(all((x in A) != (y in A) for x, y in r["edges"]), key)
    require(girth(adj) == g, key)
    low = min(distances(adj, x)[y] for x in ports for y in ports if x != y)
    row = min(D[c], distances(adj, b)[d])
    if key.startswith("odd"):
        require(row == low == g - 5, key)
    elif n in (70, 126):
        require(low >= 5 and row >= g - 1, key)
        if n == 70:
            require(D[b] >= 6 and distances(adj, c)[d] >= 6, key)
    else:
        require(low >= g - 3, key)
    req = [[(x, y)] for x in (a, b) for y in (c, d)]
    req += [[(a, b), (c, d)], [(a, c), (b, d)], [(a, d), (b, c)]]
    req += [[(c, d) if x in A else (a, b)] for x in range(n)]
    require(len(req) == len(r["routes"]), key)
    for i, (paths, pairs) in enumerate(zip(r["routes"], req)):
        require(len(paths) == len(pairs), (key, i))
        used = []
        for path, ends in zip(paths, pairs):
            require((path[0], path[-1]) == ends, (key, i))
            require(
                all(x in V for x in path)
                and all(y in adj[x] for x, y in zip(path, path[1:])),
                (key, i),
            )
            used.extend(path)
        require(len(used) == len(set(used)) and set(used) == V - {i - 7}, (key, i))
    return len(req)


def bases(g):
    h = g + g % 2
    opts = options[h]
    d0 = "odd" + str(g) if g % 2 else str(opts[0])
    for d, b, c in product(opts, repeat=3):
        if d == 126:
            continue
        keys = (d0, str(d), str(b), str(c))
        n = 12 + sum(len(data[k]["routes"]) - 7 for k in keys)
        yield n, keys


def assembly(keys):
    edges, ports = [], []
    off = 12
    for k in keys:
        r = data[k]
        edges.extend((off + x, off + y) for x, y in r["edges"])
        ports.append([[off + x for x in row] for row in r["ports"]])
        off += len(r["routes"]) - 7
    for h in range(2):
        edges.append((6 * h, 6 * h + 1))
        for r, c in product(range(2), repeat=2):
            v = 6 * h + 2 + 2 * r + c
            edges.extend(
                [
                    (v, 6 * h + r),
                    (v, ports[h][r ^ c][r]),
                    (v, ports[2 + c][r ^ (h * c)][h]),
                ]
            )
    return off, edges


def runs(g):
    step = options[g + g % 2][0] - 2
    choices = dict(bases(g))
    s = start[g]
    return sorted({n for n in choices if n < s} | set(range(s, s + step, 2)))


def check():
    count = check_piece("odd9", 10, 68) + check_piece("odd11", 12, 162)
    for h, sizes in options.items():
        for n in sizes:
            count += check_piece(str(n), h, n)
    require(len(data) == 21 and count == 3043, "catalogue size")
    print("Checked", len(data), "pieces and", count, "path covers.")
    for g in start:
        choices = dict(bases(g))
        early = {
            9: [],
            10: [],
            11: [546, 548, 550, *range(582, 594, 2)],
            12: [508, 510, 512, *range(544, 556, 2)],
        }
        require([n for n in runs(g) if n < start[g]] == early[g], "early orders")
        for n in runs(g):
            m, E = assembly(choices[n])
            G = graph(m, E)
            require(n == m and all(len(w) == 3 for w in G) and girth(G) == g, (g, n))
        print(
            "girth",
            g,
            "earlier",
            [n for n in runs(g) if n < start[g]],
            "base interval",
            start[g],
            "through",
            max(runs(g)),
            "step",
            options[g + g % 2][0] - 2,
        )


if __name__ == "__main__":
    check()
