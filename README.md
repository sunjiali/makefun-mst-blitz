# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun bounty](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![make.fun rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/sunjiali/makefun-mst-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard)
[![make.fun reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/sunjiali/makefun-mst-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

[![make.fun bounty](https://img.shields.io/badge/make.fun-u--hamsyh--minimum--spanning--tree--blitz--fastest--solver--0ebf78fa-blue)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![repo](https://img.shields.io/badge/github-sunjiali%2Fmakefun--mst--blitz-black)](https://github.com/sunjiali/makefun-mst-blitz)
[![language](https://img.shields.io/badge/python-3.13%20stdlib%20only-yellow)](#approach)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Entry for the make.fun bounty
[`u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa`](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa):
read one weighted undirected graph, write the exact total weight of its
minimum spanning tree, or `-1` when it is disconnected. Every entry that
passes the hidden suite is timed; the fastest exact solver wins.

## Contract

- `main.py` at the repository root, Python 3.13, standard library only.
- Reads the only `/input/<id>.in` file and writes `/output/<id>.out`;
  with no such file it reads standard input and prints, as the brief
  originally described.
- First line `n m`, then `m` lines `u v w` (0-based endpoints).
  Limits: `1 <= n <= 50,000`, `0 <= m <= 100,000`, `0 <= w < 2^62`.
  Self-loops and parallel edges occur; the answer can exceed `2^63`
  and is written in full as an exact integer. One vertex answers `0`.

## Approach

Kruskal, with each stage on its fastest measured standard-library route,
since at these sizes parsing, sorting and the union-find scan dominate:

- **Parsing** — the format is plain decimal integers separated by one
  space or LF, one `bytes.translate` away from a JSON array, so the C
  JSON scanner builds the int list faster than `map(int, data.split())`.
  Input in any other shape falls back to `map(int, ...)`.
- **Sorting** — each edge is packed into one int,
  `(w << 32) | (u << 16) | v`, so sorting is a plain C sort of ints by
  weight (order-preserving even for negative weights, which are handled
  although the tests do not use them). `n >= 65536` sorts tuples instead.
- **Union-find** — union by size, path halving, a same-parent fast skip
  for self-loops and intra-component edges, and an early exit as soon as
  the tree is complete, so heavier edges are never scanned.

Heap Prim was measured and rejected: sparse graphs pay for adjacency
lists, and dense graphs finish sooner via sort plus a short scan than by
building a matrix.

## Verification

Quick smoke test: feeding a 3-vertex triangle with edge weights 1, 2 and
3 on standard input prints `3`.

Checked against the kit's public examples (including the 17,600-vertex /
50,600-edge practice case) and against an independent reference Kruskal
on randomised graphs covering disconnected graphs, negative and equal
weights, self-loops, parallel edges, zero weights and weights near
`2^62`.

## License

MIT — see [LICENSE](LICENSE).
