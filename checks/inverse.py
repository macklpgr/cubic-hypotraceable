"""Exhaust the boundary data in the inverse argument. No input-size bound."""

from itertools import combinations, product
from collections import Counter
from verify import need, linked


def split_options():
    # Name each port by its seam edge. A permutation at the seam is
    # absorbed in these names. Try all four ways to put back x,y.
    for ports in product(range(2), repeat=4):
        for t in range(1, 5):
            limit = [3, 3]  # shore size truncated at three
            for x, y in product(range(2), repeat=2):
                roots = (x, x, y, y)
                k = t + (x != y) + sum(a != b for a, b in zip(ports, roots))
                if k < 3:
                    break
                if k == 3:
                    if x != y:
                        break
                    limit[1 - x] = 1
            else:
                if all(ports.count(i) <= limit[i] or limit[i] == 3 for i in range(2)):
                    yield ports, t, limit


def cuts():
    S = list(split_options())
    need(min(t for _, t, _ in S) == 2, "one internal edge")
    plain = [((j,) * 4, 0, [3 * (1 - j), 3 * j]) for j in range(2)]
    counts = Counter()
    for k in range(3):
        for split in combinations(range(5), k):
            options = [
                ([r for r in S if k == 1 or r[1] == 2] if i in split else plain)
                for i in range(5)
            ]
            for row in product(*options):
                cost = sum(
                    a[1] + sum(i != j for i, j in zip(a[0][2:], b[0][:2]))
                    for a, b in zip(row, row[1:] + row[:1])
                )
                if not 1 <= cost <= 4:
                    continue
                counts[cost, k] += 1
                small = min(sum(r[2][i] for r in row) for i in range(2))
                if cost <= 3:
                    need(small <= 1, "small cut")
                if k == 2:
                    need(
                        (split[1] - split[0]) % 5 in (1, 4) and small <= 2, "two splits"
                    )
                if k == 1:
                    need(len({a[0] for a, t, _ in row if t == 0}) == 1, "one split")
                if k == 0:
                    need(cost == 4, "interval")
    print("Cut records by (size, splits)", sorted(counts.items()))


def competitors():
    # Restrict a candidate spanning path of a double or spanning
    # cycle through a triple. Each complete old block must pair
    # on the left only, right only, or separately on both sides.
    opts = [[(0, 1)], [(2, 3)], [(0, 1), (2, 3)]]
    for n in (2, 3):
        trials = 0
        for row in product(opts, repeat=n):
            for swaps in product(range(2), repeat=n - 1):
                adj = [set() for _ in range(4 * n)]

                def link(a, b):
                    adj[a].add(b)
                    adj[b].add(a)

                for j, edges in enumerate(row):
                    for a, b in edges:
                        link(4 * j + a, 4 * j + b)
                active = {x for x, v in enumerate(adj) if v}
                for j, swap in enumerate(swaps):
                    for r in range(2):
                        x, y = 4 * j + 2 + r, 4 * j + 4 + (r ^ swap)
                        if x in active and y in active:
                            link(x, y)
                ends = {x for x in active if len(adj[x]) == 1}
                if not ends <= {0, 1, 4 * n - 2, 4 * n - 1}:
                    continue
                if n == 2 and len(ends) != 2:
                    continue
                trials += 1
                if n == 2:
                    need(not linked(adj, active), "spanning pair")
                else:
                    # A proper closed component cannot reach the remaining graph.
                    seen = set(ends)
                    for _ in active:
                        seen.update(*(adj[v] for v in tuple(seen)))
                    need(active - seen, "triple with no closed circuit")
        need(trials > 0, "empty test")
        print(n, "old blocks:", trials, "compatible records, all excluded")


if __name__ == "__main__":
    cuts()
    competitors()
