# Cubic hypotraceable graphs of prescribed girth

Mack Grenfell · Preprint version 1 · 22 December 2026

[Paper](main.pdf) · [LaTeX](main.tex) · [Verification transcript](verification.txt) · [Finite supplement](supplement/README.md) · [Citation](CITATION.cff)

A hypotraceable graph has no spanning path. Delete any one vertex and a spanning path exists. We construct simple cubic examples of order $N$ and exact girth $g$, with vertex connectivity three and cyclic edge-connectivity four. The proof also recovers the five blocks in any cubic instance of Thomassen’s circular join, up to the symmetries of the circle.

## The ranges

For every even $N\ge 2^{64}$ and every integer $4\le g\le L-\log_2 L-24$, where $L=\log_2 N$, the construction works. At each even target we can also require bipartiteness. Section 9 gives smaller sufficient starts at girths 4 to 12, including 480 at eight, 1,080 at nine and ten, 1,994 at eleven and 1,956 at twelve.

Let $H=2\lceil g/2\rceil$. Write $U$ for the number of isomorphism classes in the indicated column. For each row fix $C$ **strictly above** the entry. Take sufficiently large even $N\ge C2^H$, with $g\ge4$ integral and even in the bipartite column. Counting logs are natural.

| Conclusion | General | Bipartite |
|---|---:|---:|
| $\log U=(N/2)\log N+O_C(N)$ | 128/9 | 32 |
| $\log U\ge(N/2)\log N-(N/4)(\log\log N+\log\log\log N)-O_C(N)$ | 32/9 | 8 |
| Existence with explicit sufficient orders in Theorem 7 | 32/9 | 8 |

For the last row put $Q=4$ or $9$ respectively and $m=2\lfloor(N-10)/(2Q)\rfloor$. One sufficient test is $m\ge\max(2^{64},4\cdot2^H)$. Another is $0<\eta\le1/8$, $\log_2m\ge2^{21}/\eta^2$ and $m\ge(8/9)(1+\eta)2^H$. Taking $\eta=1/8$ gives $m\ge2^H$ from $\log_2m\ge2^{27}$. These are existence tests only.

The logarithmic construction uses [Cubic hypohamiltonian graphs of prescribed girth, v2](https://hexagonmath.org/abs/2612.04422v2). The counting and larger explicit ranges use [Counting cubic hypohamiltonian graphs of prescribed girth, v1](https://hexagonmath.org/abs/2612.04838v1), specifically [Corollary 10](https://github.com/macklpgr/counting-cubic/blob/v1/many.tex#L1023-L1037), the constructions for [Theorem 2](https://github.com/macklpgr/counting-cubic/blob/v1/many.tex#L71-L80) and the [§12 proof with preliminary tag separation](https://github.com/macklpgr/counting-cubic/blob/v1/many.tex#L1344-L1448). The transfer takes interiors from the actual four-piece assemblies. Their source orders sum to $N-10$. The direct join of five punctured inputs in §3 instead uses $N+10$.

## Delete a vertex

Figure 1 in the paper shows the ten joins. Try vertex 28 in the 480-vertex example.

```sh
python3 -B checks/delete.py 480 28 --summary
```

The route runs through the following blocks. Each entry counts the vertices on that visit.

```text
 X4       X3       X4       X0       X1       X2       X1
 10  ───  96  ───  86  ───  95  ───  70  ───  96  ───  26
```

Here $X_0$ has lost a vertex. The 479 remaining vertices occur once each, joined by 478 edges. Drop `--summary` to print the actual path. Omit the vertex to try successive deletions interactively. This command checks the individual path. Use the verifier for the whole graph.

| Order | Girth | Bipartite certificate | Data |
|---:|---:|:---:|---|
| 480 | 8 | | [480-8.xz](checks/480-8.xz) |
| 1,100 | 8 | Yes | [1100-8.xz](checks/1100-8.xz) |
| 1,958 | 11 | | [1958-11.xz](checks/1958-11.xz) |
| 4,460 | 12 | Yes | [4460-12.xz](checks/4460-12.xz) |

Each xz stream starts with one JSON line containing `n`, undirected `edges` and `parts`. A part lists two wings, the middle vertices and the two ordered sides. A wing lists its vertices, the outer and inner pairs and the vertex sets of inserted pieces. Subsequent lines give a zero-based deleted vertex followed by the spanning path. [verify.py](checks/verify.py) needs only that file and the Python standard library. It reconstructs the projection and checks every path, degree, edge and claimed girth. With the optional last argument it also checks the bipartition.

```sh
python3 -B checks/verify.py checks/4460-12.xz 12 bipartite
python3 -B checks/build.py 1080-9 sample.xz
python3 -B checks/verify.py sample.xz 9
```

Choose a new filename for generation. The uncompressed path lists take quadratic space. Without arguments the generator verifies its examples in memory and compares the four stored certificates record by record.

## Replay

Run from this directory. All mathematical checks work offline. Use Python 3.10 or later with `lzma`, and Lean 4.24.0 with the standard library for the formal checks. No Mathlib or solver is needed. Use the pinned compiler already installed on your path. The scripts run sequentially with one Lean worker.

```sh
shasum -a 256 -c SHA256SUMS
sh verify.sh --quick
sh verify.sh > replay.txt
diff -u verification.txt replay.txt
```

The quick run covers the local catalogue, seed graphs, order sums, cuts, mixed exteriors, negative controls and the 7,998 stored paths. The complete run adds the exchange tests, regeneration, growth, mixed joins, finite supplement and both Lean files. Use `--python` or `--lean` for either part. Software version lines can differ. The optional larger cycle replay is described in the [supplement](supplement/README.md).

| Check | Scope |
|---|---|
| [Local pieces](checks/local.py) and [seeds](checks/seeds.py) | 3,316 path systems in 30 pieces, exterior lengths, consecutive even orders and nine hypohamiltonian witnesses |
| [Inverse](checks/inverse.py) and [interfaces](checks/interfaces.py) | Finite boundary records under the input cut inequalities, competing doubles and triples, actual exterior forests, ordinary and padded short arcs, rounding residues |
| [Standalone verifier](checks/verify.py) and [negative tests](checks/tests.py) | Five local obstructions per graph via complementary matchings, including both terminal closures, plus 12 rejection tests |
| [Generator](checks/build.py) and [insertions](checks/grow.py) | Eleven base examples and four grown ones, 22,944 deletion paths altogether, including the stored four |
| [Mixed joins](checks/mixed.py) | Orders 1,126, 1,146 and 2,080, with 4,352 further deletion paths including 196 uses of two through paths |
| [Separation](checks/separate.py) and [inversion](checks/exchange_check.py) | Adapted from Counting v1. Preliminary moves through seven indices and distant-tag inversions through six. These finite tests do not establish the uniform estimates. |
| [Wing](lean/Wing.lean) | Projected degrees and reachability for 21 requests, enumeration of all 20 complementary matchings for four ends, and separating cuts after both closures and all marks |
| [Transfer](lean/Transfer.lean) | Local cut and pairing implications, odd arc lengths, source-order arithmetic and the numerical implication in the 508 bound |

The transcript reports Lean dependencies. The finite evaluations use kernel reduction. The graph interpretation, the infinite constructions and the counting transfers are written proofs. The proofs of the earlier results have their own scope. In particular the earlier cubic formalisation does not cover the path theorems.

## Build and provenance

Run `sh build.sh` with pdfLaTeX, the Palatino fonts from `mathpazo`, TikZ and the packages listed in [main.tex](main.tex). The script builds in a fresh temporary directory, checks the log and replaces the reading PDF on success. All three diagrams are in the TeX source.

The shared [piece catalogue](checks/catalogue.json.xz) contains the girth-eight pieces from cubic v2, the 21 entries documented in [Seeds.md](supplement/Seeds.md), four small pieces and a 36-vertex piece obtained by removing two edges of the cubic search graph. [seeds.json](checks/seeds.json) contains individual graph6 witnesses from the [House of Graphs lists](https://houseofgraphs.org/meta-directory/hypohamiltonian). No search completeness is needed.

Mack Grenfell directed the work. OpenAI Codex generated the mathematics, manuscript, figures and checks, including the adaptation of the earlier cubic and Counting materials. No human verification, peer review or priority is claimed. This is the first version. No public identifier is assigned here.
