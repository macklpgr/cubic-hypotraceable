# Reconstructing the 21 pieces

The files in this note use vertices starting at zero. After the indicated operations relabel surviving vertices in increasing order, starting from zero. All edges and the order of the ports are in [the compressed catalogue](../checks/catalogue.json.xz). Run `python3 -B supplement/seeds21.py` to compare all 21 entries.

## Two starting graphs

Take the [Harries graph](https://mathworld.wolfram.com/HarriesGraph.html) on 70 vertices and [Tutte 12-cage](https://en.wikipedia.org/wiki/Tutte_12-cage) on 126 vertices. These are their LCF strings. Begin with the cycle on N vertices. From every vertex i join i to i plus the corresponding entry, with indices and vertices taken cyclically. Count the two occurrences of the same chord just once.

    70    (−33,−27,27,−21,−13,13,19,29,−29,33,21,−19,−13,13) × 5
    126   (17,27,−13,−59,−35,35,−11,13,−53,53,−27,21,57,11,−21,−57,59,−17) × 7

| Key | Starting order | Operation | Port lists before relabelling |
|---|---:|---|---|
| 68 | 70 | Remove vertices 0 and 1 | (2,44) (37,69) |
| 70 | 70 | Remove edges 0–1 and 18–19 | (0,18) (1,19) |
| odd9 | 70 | Remove vertices 0 and 59, add edge 58–37 | (60,38) (1,69) |
| 124 | 126 | Remove vertices 0 and 1 | (2,28) (17,125) |
| 126 | 126 | Remove edges 0–1 and 6–7 | (0,6) (1,7) |

## Additional orders

For these rows, begin with an N-cycle. Given a list d of length b, add just the chords from 2i to 2i + d[i mod b], modulo N. There is one chord per even vertex. Remove the two vertices in the third column. The two ports in the even class come first. Sort each class in increasing order. The search assigned one residue class of chords at a time, rejecting the orbit if it created a cycle shorter than the target.

| Key | N | Remove | d |
|---:|---:|:---|:---|
| 76 | 78 | 0,1 | 9,13,21,37,57,13,41,31,13,55,17,9,35 |
| 78 | 80 | 0,1 | 9,25 |
| 88 | 90 | 0,1 | 9,17,37 |
| 90 | 92 | 0,1 | 9,25 |
| 94 | 96 | 0,1 | 9,57 |
| 160 | 162 | 0,161 | 11,41,65 |
| 166 | 168 | 0,1 | 19,63,89,139,39,89 |
| 178 | 180 | 0,179 | 17,77,137 |
| 180 | 182 | 3,4 | 11,19,65,101,151,21,45 |
| 184 | 186 | 0,1 | 15,57,81 |
| 188 | 190 | 0,1 | 11,25,59,89,121 |
| 190 | 192 | 1,2 | 15,123,147 |
| 196 | 198 | 0,197 | 11,53,77 |
| 202 | 204 | 0,203 | 13,43,139 |
| 208 | 210 | 9,10 | 11,53,89 |

For **odd11** use the N = 162 graph above. Keep all vertices and remove edges 0–1 and 18–19. Take port lists (0,18) and (19,1). The first pair across lists has distance seven. The outside return through one row supplies four more edges.

## Finding and checking the covers

For each demand remove the specified vertex if any. Set the desired internal degree to one at the prescribed ends and two elsewhere. In these pieces, the excess over that degree is always zero or one for feasible demands. The omitted edges form a perfect matching on the vertices of excess one. Branch on an uncovered vertex with fewest remaining choices, find a matching, then trace the complement from each required start. Accept only the requested pairings with no residual cycles. A failed bounded search says nothing about nonexistence.

For ports (a,b), (c,d), the initial four catalogue entries join ac, ad, bc, bd. The next three realise ab|cd, ac|bd, ad|bc. Entry 7+v gives the spanning path after deletion of v. The checker tests the actual path lists and needs no matching solver.
