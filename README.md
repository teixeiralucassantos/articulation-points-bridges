# articulation-points-bridges

Articulation points and bridges in an undirected graph, built
entirely from scratch via Tarjan's algorithm: a single DFS finds
every vertex whose removal would disconnect the graph, and every
edge whose removal would, without ever actually removing anything.

## Decisions worth knowing

- **Each vertex tracks a discovery time and a "low-link" value**
  (the earliest discovery time reachable from its DFS subtree via
  at most one back edge). A non-root vertex `v` is an articulation
  point exactly when some child's subtree has no back edge reaching
  strictly above `v` (`low[child] >= discovery[v]`) - meaning that
  child's whole branch has no other way out except through `v`.
- **The DFS root needs a separate rule**: it's an articulation
  point exactly when it has more than one child in the DFS tree,
  since those children's subtrees would then have no path to each
  other except through the root.
- **An edge `(u, v)` (with `v` a DFS-tree child of `u`) is a
  bridge exactly when `v`'s subtree has no back edge reaching `u`
  or anything above it** (`low[v] > discovery[u]`) - if such a
  back edge existed, it would provide an alternate route once the
  direct edge is removed.
- **The DFS is implemented iteratively**, with an explicit stack
  standing in for the call stack (each frame remembers which
  neighbor it was partway through processing) - so a long path
  through a large graph never risks hitting Python's recursion
  limit, unlike a naive recursive implementation.

## Usage

```python
from articulation_points_bridges import find_articulation_points, find_bridges

vertices = [0, 1, 2, 3]
edges = [(0, 1), (1, 2), (2, 3)]
find_articulation_points(vertices, edges)   # {1, 2}
find_bridges(vertices, edges)                # every edge is a bridge here
```

## Tests

`pytest` (5 tests) plus an end-to-end demo: an office-network
scenario where a single router and its one connecting link are
correctly flagged as critical, classic examples (a path graph, two
triangles joined by one edge, a cycle with no weak points at all),
and 150+ random connected graphs matched against a brute-force
reference that actually removes each vertex or edge and checks
connectivity directly.

- `test_many_random_connected_graphs_match_a_brute_force_removal_check`
  is the strongest available correctness check - confirming the
  single-pass discovery-time/low-link computation never misses or
  falsely reports a cut vertex or bridge, verified against ground
  truth obtained by literally removing things and testing
  connectivity.

## Known limitations

- Only simple undirected graphs are supported; multigraphs (with
  parallel edges between the same two vertices, which should never
  be treated as bridges of each other) are out of scope - the
  current parent-tracking logic assumes at most one edge between
  any pair of vertices.
- The brute-force reference used in testing is O(V·E) or O(E²), so
  it's only run on small graphs (up to 9 vertices); the Tarjan
  implementation itself scales to much larger graphs in O(V + E).
