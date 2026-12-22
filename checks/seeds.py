"""Small hypohamiltonian inputs. Enumerate perfect matchings on vertices of excess degree."""

from pathlib import Path
from verify import linked, exact_girth, need


def read(s):
    n = ord(s[0]) - 63
    bits = iter("".join(format(ord(c) - 63, "06b") for c in s[1:]))
    return n, [(i, j) for j in range(n) for i in range(j) if next(bits) == "1"]


def flower(t):
    E = [(4 * i, 4 * i + j) for i in range(t) for j in (1, 2, 3)]
    E += [(4 * i + j, 4 * (i + 1) + j) for i in range(t - 1) for j in (1, 2, 3)]
    return 4 * t, E + [(4 * t - 3, 1), (4 * t - 2, 3), (4 * t - 1, 2)]


def check(n, E, g):
    A = [set() for _ in range(n)]
    for u, v in E:
        A[u].add(v)
        A[v].add(u)
    need(all(len(t) == 3 for t in A), "degrees")
    exact_girth(A, g)

    def has_cycle(d):
        V = set(range(n)) - {d}
        a = [S & V for S in A]

        def rec(free):
            if not free:
                return linked(a, V)
            u = min(free, key=lambda x: len(a[x] & free))
            for v in a[u] & free:
                a[u].remove(v)
                a[v].remove(u)
                ok = rec(free - {u, v})
                a[u].add(v)
                a[v].add(u)
                if ok:
                    return True
            return False

        return rec({x for x in V if len(a[x]) == 3})

    need(not has_cycle(None) and all(has_cycle(v) for v in range(n)), "HH")
    print("checked HH", n, g)


if __name__ == "__main__":
    import json

    for s, g in json.loads(Path(__file__).with_name("seeds.json").read_text()):
        check(*read(s), g)
    check(*flower(7), 6)
    check(*flower(9), 6)
