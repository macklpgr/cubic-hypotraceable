# Four-piece examples at girths 9 to 12

Supporting data for [Cubic hypotraceable graphs of prescribed girth](../main.pdf), 22 December 2026. This catalogue extends the finite examples in [Cubic hypohamiltonian graphs of prescribed girth, v2](https://hexagonmath.org/abs/2612.04422v2). It supplies the 21 larger pieces used in the Paths paper. The graphs in this table are **hypohamiltonian**. Each has a spanning cycle after every single vertex deletion and none before deletion.

| Girth | Smallest here | Other orders below the start | Every even order from |
|---|---:|---|---:|
| 9 | 284 | | 284 |
| 10 | 284 | | 284 |
| 11 | 546 | 548, 550 and even 582–592 | 600 |
| 12 | 508 | 510, 512 and even 544–554 | 562 |

The 508 lower bound below concerns this four-piece assembly only. The order starts are sufficient. The results on paths use a different count of pieces and outside vertices.

## Reproduction

Run from the repository root with Python 3.10 or newer and its standard library. All data are in the [shared catalogue](../checks/catalogue.json.xz). The [seed descriptions](Seeds.md) specify the graphs and the numbering of ports.

```sh
python3 -B supplement/seeds21.py
python3 -B supplement/check.py
python3 -B supplement/replay.py
python3 -B supplement/replay.py 12 684
```

The first command reconstructs the 21 edge sets and ordered port lists. The second checks 3,043 local path systems, including **all three** pairings at each piece. It computes the finite sums and checks the girth and degrees on 206 base assemblies, counting each girth separately. The third constructs the four smallest examples in the table and verifies all deletion cycles and the obstruction. The fourth uses one insertion. For the optional longer replay of every base plus two insertion examples per girth, use `python3 -B supplement/replay.py --all`. This optional run is outside the recorded transcript.

To save one witness, supply a new directory. The last command checks just the three plain text files. Orders, edges, colours and paths are checked independently of the generator. The cycle file has one line per deleted vertex, starting at zero, with the last-to-first edge implicit.

```sh
python3 -B supplement/replay.py 12 508 witness
python3 -B supplement/verify_cycles.py witness/g12n508.edges witness/g12n508.cycles 12 witness/g12n508.labels
```

## Construction and verification

Use two six-vertex trees and four pieces, as in §6 of the paper. In half $h$, the leaf in row $r$, column $c$ meets $D_h$ at colour $r\oplus c$ and $B_c$ at colour $r\oplus hc$. Within its colour use index $r$ on $D_h$ and index $h$ on $B_c$. This convention reverses the local colour names on $D_0$ relative to the displayed formula in the paper and indexes both $B$ pieces by half. These are local relabellings. The balance argument is unchanged, and all pairings are available.

The four ordinary paths join opposite colours. Each deletion leaves a spanning path joining the ports of the opposite colour. The two-path covers and deletion paths lift the external selections as in [Lemma 3 of cubic v2](https://github.com/macklpgr/cubic-hypohamiltonian/blob/v2/paper/cubic.tex). For the actual examples, `pieces.py` enumerates external selections by degree, balance and connectivity. The separate `verify_cycles.py`, adapted from [the v2 verifier](https://github.com/macklpgr/cubic-hypohamiltonian/blob/v2/cert/verify.py), checks the full cycles and the quotient on 20 labels. Each balanced piece projects to two labels. A spanning cycle would use one or two attachments of each colour. In the first case put in the edge joining the labels, in the second omit it. This yields a 2-factor connected after restoring all four label edges. None of the 36 complements of perfect matchings is connected after this restoration.

| Girth | Fixed $D_0$ | $D_1$ | Each $B$ |
|---|---|---|---|
| 9, 10 | odd9, 68 respectively | 68, 70, 76, 78, 88, 90, 94 | Same |
| 11, 12 | odd11, 124 respectively | 124, 160, 166, 178, 180, 184, 188, 190, 196, 202, 208 | Same plus 126 |

Let $h$ be the least even integer at least the target $g$. Ordinary wide pieces have girth $h$ and port distances at least $h-3$. In odd9 and odd11 the minimum is $g-4$ at 02, closed through a row in four edges. For 70 and 126 the minimum is at least five, with 02 and 13 at least $h-1$. A one-visit return in a $B$ piece must use 02 or 13. In $D_1$ any other return costs at least five, and 126 is excluded there. Two visits already cost at least fourteen. The fixed piece therefore supplies exact girth internally or via its row.

The sum of the four orders plus twelve gives the base runs 284–348 for 9 and 10, 600–720 for 11, and 562–682 for 12, in steps of two. Now grow only $D_1$, by the insertion lemma in §9 of the paper, with 68 or 124 respectively. This adds 66 or 122 vertices and keeps the distinguished cycle. Each run covers all even residues of the corresponding increment. This induction is a written argument.

## The lower bound for this assembly at girth twelve

Consider a balanced bipartite piece with $m$ vertices per side, two degree-two ports per side, all other degrees three, and girth at least twelve. From a fixed starting vertex the nonbacktracking walks of lengths 1, 3 and 5 have distinct endpoints across all three lengths. A repetition gives a cycle of length at most ten. In the cubic tree there would be $3+12+48=63$ endpoints.

Sum over starts on one side. At length $j$ the two starting ports lose at most $2\cdot 2^{j-1}$ walks. At depth $1\le i<j$ at most $2\cdot 2^i$ walks reach the two relevant ports, by reversing the walks. Each missing branch costs at most $2^{j-1-i}$ endpoints. Thus each depth costs at most $2^j$, and

$$
m^2\ge 63m-(2+24+160)=63m-186.
$$

Minimum degree two gives a cycle, so $m\ge6$. The quadratic gives $m\ge60$. If $m$ were 60 or 61, every start would lose at least two endpoints. Across both sides the four balls of radius three about ports contain at most $4(1+2+4+8)=60$ vertices. At least 60 starts are outside these balls. Their only possible losses are at depth four, one endpoint per walk reaching a port. This requires at least 120 walks. Reversal gives at most $4\cdot16=64$, a contradiction.

Hence $m\ge62$. The four pieces and twelve tree vertices require at least $4\cdot124+12=508$ vertices, attained by four copies of the punctured Tutte 12-cage. The argument uses neither flexibility nor an exhaustive graph census. It provides no global lower bound for other assemblies.

Mack Grenfell directed the work. OpenAI Codex generated the research, text and code. No human verification, peer review or priority is claimed.
