"""Regenerate the four-piece examples. Supply GIRTH ORDER [NEW_DIRECTORY]
or use --all for the full set of bases and insertion samples.
"""

import io
import sys
from itertools import product
from pathlib import Path
import check
import pieces as f
from verify_cycles import verify


def base(keys):
    labels = list(range(12))
    kind = [(t, None) for t in f.trees]
    bags = {}
    for i, (name, key) in enumerate(zip(f.pieces, keys)):
        n = len(check.data[key]["routes"]) - 7
        f.catalog[str(n)] = check.data[key]
        ids = range(len(labels), len(labels) + n)
        bag = bags[name] = f.Piece(n, ids)
        labels.extend(12 + 2 * i + bag.side[x] for x in ids)
        kind.extend((name, bag.side[x]) for x in ids)
    outside = []
    for a, b, sign in f.A:
        if sign is None:
            outside.append(f.pair(f.trees.index(a), f.trees.index(b)))
        else:
            i = int(b[2] if a[0] == "D" else b[1])
            outside.append(f.pair(bags[a].ports[sign][i], f.trees.index(b)))
    edges = set(outside).union(*(b.edges for b in bags.values()))
    cycles = []
    for d, key in enumerate(kind):
        used = {e for e, s in zip(outside, f.selected(*key)) if s == "1"}
        ends = {x for e in used for x in e}
        for covers in product(
            *(p.covers(d, ends & p.idx.keys()) for p in bags.values())
        ):
            cycle = used.union(*covers)
            if f.circuit(len(labels), cycle, d):
                cycles.append(cycle)
                break
        else:
            raise ValueError(d)
    return edges, labels, cycles, bags["D1"].cut()


def grow(edges, labels, cycles, uv, w):
    n = len(labels)
    f.catalog[str(w)] = check.data[str(w)]
    bag = f.Piece(w, [*uv, *range(n, n + w - 2)])
    replace = {}
    for i, u in enumerate(uv):
        nb = sorted(v for e in edges if u in e for v in e if v not in uv)
        check.require(len(nb) == 2, uv)
        for v, p in zip(nb, bag.ports[i]):
            replace[f.pair(u, v)] = f.pair(p, v)

    def lift(E):
        return {replace.get(e, e) for e in E if e != f.pair(*uv)}

    new = labels + [labels[uv[bag.side[i]]] for i in range(n, n + w - 2)]
    out = []
    for d in range(len(new)):
        old = cycles[uv[bag.side[d]] if d in bag.idx else d]
        active = {t for e in old & replace.keys() for t in replace[e] if t in bag.idx}
        out.append(lift(old) | bag.covers(d, active)[0])
    return lift(edges) | bag.edges, new, out, bag.cut()


def run(g, n, dest=None):
    w = check.options[g + g % 2][0]
    s = check.start[g]
    t = 0 if n < s else (n - s) // (w - 2)
    b = n - t * (w - 2)
    check.require(b in check.runs(g), ("uncovered order", g, n))
    state = base(dict(check.bases(g))[b])
    for _ in range(t):
        state = grow(*state, w)
    edges, labels, cycles, _ = state
    check.require(len(labels) == len(cycles) == n, n)
    E = "".join(f"{a} {b}\n" for a, b in sorted(edges))
    C = "".join(
        " ".join(map(str, f.circuit(n, c, d))) + "\n" for d, c in enumerate(cycles)
    )
    size, cycle, summary = verify(io.StringIO(E), io.StringIO(C), g, labels)
    check.require(size == n, n)
    print(f"g={g} n={size} deletions={n} steps={t} cycle={cycle} {summary}", flush=True)
    if dest:
        folder = Path(dest)
        folder.mkdir()
        for ext, s in [
            ("edges", E),
            ("cycles", C),
            ("labels", "".join(f"{i}\n" for i in labels)),
        ]:
            (folder / f"g{g}n{n}.{ext}").write_text(s)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        for g in check.start:
            run(g, min(check.runs(g)))
    elif sys.argv[1:] == ["--all"]:
        for g in check.start:
            for n in check.runs(g) + [
                max(check.runs(g)) + 2,
                max(check.runs(g)) + 2 * check.options[g + g % 2][0],
            ]:
                run(g, n)
    elif len(sys.argv) in (3, 4):
        run(int(sys.argv[1]), int(sys.argv[2]), *sys.argv[3:])
    else:
        sys.exit(__doc__)
