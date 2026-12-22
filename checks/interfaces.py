"""Check the actual exterior forests, port order, short arcs and order budgets."""

from itertools import product, combinations
from collections import Counter, defaultdict
from verify import need
from local import distance
from build import pattern


def exterior(bip, swaps):
    adj = defaultdict(set)
    ports = []

    def add(x, y):
        need(x != y and x not in adj[y], "external edge")
        adj[x].add(y)
        adj[y].add(x)

    def seat(xs):
        need(len(set(xs)) == 4, "attachment multiplicity")
        for x in xs:
            adj[x]
        ports.append(xs)

    def wing(i, w, mode):
        marks, edges, (o, j) = pattern(mode)
        h = lambda v: (i, w, v)
        gone = set(sum(marks, ()))
        for a, b in edges:
            if not {a, b} & gone:
                add(h(a), h(b))
        for mark in marks:
            nbr = []
            for a in mark:
                q = sorted(
                    (sum(e) - a for e in edges if a in e and e != mark),
                    key=(lambda z: z % 2) if mode == "short" else None,
                )
                need(not set(q) & gone, "adjacent marks")
                nbr.extend(map(h, q))
            seat(nbr)
        return list(map(h, o)), list(map(h, j))

    parts = []
    for i in range(5):
        if i == 4 and not bip:
            # Puncture the centres in half zero of Counting, Fig. 1.
            # Evaluate the port formula, separately for D and B slots.
            bags = [[None] * 4 for _ in range(4)]
            for h, r, c in product(range(2), repeat=3):
                leaf = (i, h, r, c)
                if h:
                    add(leaf, (i, h, r))
                bags[h][r + 2 * (r ^ c ^ (1 - h))] = leaf
                bags[2 + c][(1 - c) * h + c * r + 2 * (r ^ (h * c))] = leaf
            add((i, 1, 0), (i, 1, 1))
            for p in bags:
                need(None not in p, "unfilled port")
                seat(p)
            parts.append([[(i, 0, r, c) for c in range(2)] for r in range(2)])
            continue
        mode = ("three" if i < 4 else "four") if bip else "short"
        (a, u), (b, v) = [wing(i, w, mode) for w in range(2)]
        if mode == "four":
            mid = [(i, "m", r) for r in range(2)]
            add(*mid)
            for r in range(2):
                add(u[r], mid[r])
                add(v[r], mid[r])
        else:
            seat([u[0], v[0], u[1], v[1]])
        parts.append([[a[r], b[1 - r]] for r in range(2)])
    for i, r in product(range(5), range(2)):
        add(parts[i][1][r], parts[(i + 1) % 5][0][r ^ swaps[i]])
    deg = Counter(x for p in ports for x in p)
    need(all(deg[x] + len(adj[x]) == 3 for x in adj), "outside degrees")
    seen = set()
    for x in adj:
        if x in seen:
            continue
        q = [(None, x)]
        for parent, v in q:
            need(v not in seen, "outside cycle")
            seen.add(v)
            q.extend((v, y) for y in adj[v] if y != parent)
    ds = [[distance(adj, x, y) + 2 for x, y in combinations(p, 2)] for p in ports]
    Q = 9 if bip else 4
    need((len(ports), len(adj)) == (4 * Q, 12 * Q + 10), "size")
    need(min(map(min, ds)) >= 4, "one visit")
    if not bip:
        need(ds[0][1] == 4 and ds[0][2] > 4, "distinguish 02 from 03")
        need(ports[0][0] == (0, 0, 0) and ports[0][2] == (0, 0, 2), "row zero")
    else:
        # Enforce a proper colouring also at the expanded pairs.
        G = {v: set(nb) for v, nb in adj.items()}
        for i, p in enumerate(ports):
            for j, x in enumerate(p):
                add(x, ("slot", i, j // 2))
            add(("slot", i, 0), ("slot", i, 1))
        colours = {next(iter(G)): 0}
        q = list(colours)
        for x in q:
            for y in adj[x]:
                if y not in colours:
                    q.append(y)
                    colours[y] = 1 - colours[x]
                need(colours[x] != colours[y], "bipartite exterior")
        need(len(adj) == len(q), "connectivity")
    return min(map(min, ds))


def plants():
    # Build just the two short arcs, then delete L0 and R0.
    for g in range(7, 202, 2):
        G = g - 1
        for padded in (False, True):
            if padded and G < 8:
                continue
            e = (1 if G % 4 == 0 else 2) if padded else 1
            q = (G - 2 - 2 * e) // 4 if padded else (G - 4) // 2
            left = [("L", i) for i in range(2 * e + 1)]
            right = [("R", i) for i in range((4 if padded else 2) * q + 1)]
            ring = left + right[::-1]
            need(len(ring) == G, "plant")
            path = ring[2:]
            need(path[0] == ("L", 2) and path[-1] == ("R", 0), "port order")
            need(len(path) - 1 + 4 == g, "return")
    print("Odd 02 returns: ordinary 7..201, padded 9..201")


def orders():
    for Q in (4, 9):
        q, u = 4 * Q, 12 * Q + 10
        for r in range(Q):
            N = 10 + Q * 2**64 + 2 * r
            m = 2 * ((N - 10) // (2 * Q))
            sizes = [m + 2] * r + [m] * (Q - r)
            need(sum(a - 12 for a in sizes) + u == N, "regroup")
        print(
            "Q",
            Q,
            "slots",
            q,
            "outside",
            u,
            "record",
            u + 4 * q,
            "all rounding residues",
        )

    def sums(opts, k):
        S = {0}
        for _ in range(k):
            S = {x + y for x in S for y in opts}
        return S

    need(
        {40, 48, 50, 52, *range(56, 74, 2)}
        <= {40 + x for x in sums([0, 8, 10, 12, 16], 4)},
        "pentagons",
    )
    need(set(range(2, 16, 2)) <= sums([0, 2, 8], 5), "hexagons")
    need(set(range(0, 12, 2)) <= sums([0, 2, 4], 2) | {10}, "5 tail")
    need(
        set(range(0, 12, 2)) <= {x + y for x in sums([0, 2, 4], 2) for y in (0, 2)},
        "6 tail",
    )
    need(set(range(0, 26, 2)) == sums(range(0, 10, 2), 3), "7 tail")
    print("Small seed sums and growth residues at 5, 6, 7 passed")


if __name__ == "__main__":
    print(
        "16 slots, 32 seam choices, minimum return",
        min(exterior(False, s) for s in product(range(2), repeat=5)),
    )
    print("36 slots, name-preserving seams, minimum return", exterior(True, [0] * 5))
    plants()
    orders()
