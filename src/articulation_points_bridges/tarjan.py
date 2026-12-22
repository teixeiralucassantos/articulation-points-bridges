"""Articulation points and bridges in an undirected graph, built
from scratch via Tarjan's algorithm: a single DFS that tracks each
vertex's discovery time and "low-link" value (the earliest
discovery time reachable from its subtree via at most one back
edge) to find, without ever removing anything from the graph,
every vertex whose removal would disconnect the graph (an
articulation point) and every edge whose removal would (a bridge).

The DFS is iterative (an explicit stack standing in for the call
stack) rather than recursive, so a long path through a large graph
never risks Python's recursion limit."""

from __future__ import annotations

__all__ = ["find_articulation_points", "find_bridges"]


def _build_adjacency(vertices, edges) -> dict:
    adjacency = {v: [] for v in vertices}
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    return adjacency


def _run_tarjan_dfs(vertices, adjacency):
    """Runs the shared DFS once, returning (discovery, low,
    articulation_points, bridges). Discovery and low-link values
    are computed iteratively: each stack frame tracks which
    neighbor index it's currently processing, so the DFS can
    "return" to a parent frame and still continue from where it
    left off, the same way a recursive call would resume after a
    nested call returns."""
    discovery: dict = {}
    low: dict = {}
    parent: dict = {}
    articulation_points: set = set()
    bridges: list[tuple] = []
    timer = [0]

    for start in vertices:
        if start in discovery:
            continue

        root_children = 0
        # Each stack entry is [vertex, neighbor_iterator].
        stack = [[start, iter(adjacency[start])]]
        discovery[start] = low[start] = timer[0]
        timer[0] += 1

        while stack:
            vertex, neighbors = stack[-1]
            advanced = False

            for neighbor in neighbors:
                if neighbor not in discovery:
                    parent[neighbor] = vertex
                    if vertex == start:
                        root_children += 1
                    discovery[neighbor] = low[neighbor] = timer[0]
                    timer[0] += 1
                    stack.append([neighbor, iter(adjacency[neighbor])])
                    advanced = True
                    break
                elif neighbor != parent.get(vertex):
                    # A back edge: tightens this vertex's low-link
                    # to however early that ancestor was discovered.
                    low[vertex] = min(low[vertex], discovery[neighbor])

            if advanced:
                continue

            stack.pop()
            if stack:
                parent_vertex = stack[-1][0]
                low[parent_vertex] = min(low[parent_vertex], low[vertex])

                if parent_vertex != start and low[vertex] >= discovery[parent_vertex]:
                    articulation_points.add(parent_vertex)

                if low[vertex] > discovery[parent_vertex]:
                    bridges.append((parent_vertex, vertex))

        if root_children > 1:
            articulation_points.add(start)

    return discovery, low, articulation_points, bridges


def find_articulation_points(vertices: list, edges: list[tuple]) -> set:
    """Every articulation point (cut vertex) of the undirected
    graph given by `vertices` and `edges`: a vertex whose removal
    (along with its incident edges) would increase the number of
    connected components. The root of each DFS tree is an
    articulation point exactly when it has more than one child in
    that tree (meaning those children's subtrees have no other way
    to reach each other); any other vertex v is an articulation
    point exactly when some child's subtree has no back edge
    reaching strictly above v (low[child] >= discovery[v])."""
    adjacency = _build_adjacency(vertices, edges)
    _, _, articulation_points, _ = _run_tarjan_dfs(vertices, adjacency)
    return articulation_points


def find_bridges(vertices: list, edges: list[tuple]) -> list[tuple]:
    """Every bridge of the undirected graph given by `vertices` and
    `edges`: an edge whose removal would increase the number of
    connected components. An edge (u, v), with v a DFS-tree child
    of u, is a bridge exactly when v's subtree has no back edge
    reaching u or anything above it (low[v] > discovery[u]) - if it
    did, that back edge would provide an alternate route once the
    tree edge is removed."""
    adjacency = _build_adjacency(vertices, edges)
    _, _, _, bridges = _run_tarjan_dfs(vertices, adjacency)
    return bridges
