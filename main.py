"""Exact minimum spanning tree total weight, optimised for speed.

Input (kit contract): the only ``/input/<id>.in`` file; the answer is
written to ``/output/<id>.out``.  When no such file exists the graph is
read from standard input and the answer printed, so the program also
works exactly as the original brief describes.

Format: first line ``n m``, then ``m`` lines ``u v w`` with 0-based
endpoints.  Output the exact MST total weight, or ``-1`` if the graph
is disconnected.  One vertex answers ``0``.  Self-loops never join a
tree and parallel edges are fine; weights may be any integer (the
hidden tests use ``0 <= w < 2**62``, ``n <= 50_000``, ``m <= 100_000``)
and the total is an exact Python int, however large.

Method: Kruskal.  The hot costs at these sizes are parsing ~300k
integers, sorting the edges and scanning them with union-find, so each
stage uses the fastest standard-library route measured for it:

* Parsing: the input format is plain decimal integers separated by one
  space or LF, which is one ``bytes.translate`` away from a JSON array;
  the C JSON scanner then builds the int list faster than
  ``map(int, data.split())``.  Anything that is not in that exact shape
  (tabs, repeated spaces, ...) falls back to ``map(int, ...)``.
* Sorting: for ``n < 65536`` each edge is packed into a single int
  ``(w << 32) | (u << 16) | v`` in one comprehension, so the sort is a
  plain C sort of ints ordered by weight (packing is order-preserving
  even for negative ``w``, and ``packed >> 32`` recovers ``w``).
  Larger ``n`` sorts ``(w, u, v)`` tuples instead.
* Union-find: union by size with path halving, a same-parent fast skip
  (covers self-loops and edges inside one component), and an early
  exit the moment the tree has ``n - 1`` edges, so heavier edges are
  never scanned.  Kruskal beats heap Prim here: sparse graphs would
  pay for adjacency lists, and dense graphs finish after sorting plus
  a short scan instead of building a matrix.
"""

import os
import sys

_TRANSLATE = bytes.maketrans(b" \n", b",,")


def _parse_ints(data):
    """Return every integer in *data* as a list, fastest route first."""
    try:
        from json import loads

        return loads(b"[" + data.rstrip().translate(_TRANSLATE) + b"]")
    except Exception:
        return list(map(int, data.split()))


def solve(data):
    """MST total weight of the graph in *data* (bytes), or -1."""
    if not data:
        return -1
    # Header first: two cheap exits that skip parsing every edge.
    nl = data.find(b"\n")
    head = data[:nl].split() if nl >= 0 else data.split()
    if len(head) < 2:
        return -1
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return 0
    if n < 1 or m < n - 1:
        return -1

    a = _parse_ints(data)
    it = iter(a)
    next(it, None)
    next(it, None)

    parent = list(range(n))
    size = [1] * n
    total = 0
    need = n - 1

    if n < 65536:
        edges = [(w << 32) | (u << 16) | v for u, v, w in zip(it, it, it)]
        edges.sort()
        for p in edges:
            u = (p >> 16) & 65535
            v = p & 65535
            ru = parent[u]
            rv = parent[v]
            if ru == rv:
                continue
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            parent[u] = ru
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            parent[v] = rv
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += p >> 32
                need -= 1
                if not need:
                    break
    else:
        edges = [(w, u, v) for u, v, w in zip(it, it, it)]
        edges.sort()
        for w, u, v in edges:
            ru = parent[u]
            rv = parent[v]
            if ru == rv:
                continue
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            parent[u] = ru
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            parent[v] = rv
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                need -= 1
                if not need:
                    break

    return total if not need else -1


def main():
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
        if names:
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                answer = solve(fh.read())
            os.makedirs("/output", exist_ok=True)
            with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                fh.write(str(answer) + "\n")
            return
    sys.stdout.write(str(solve(sys.stdin.buffer.read())) + "\n")


if __name__ == "__main__":
    main()
