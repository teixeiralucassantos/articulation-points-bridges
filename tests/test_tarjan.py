import random

from articulation_points_bridges import find_articulation_points, find_bridges


def _is_connected(vertices: list, edges: list[tuple]) -> bool:
    if not vertices:
        return True
    adjacency = {v: [] for v in vertices}
    for u, v in edges:
        adjacency[u].append(v)
        adjacency[v].append(u)
    seen = {vertices[0]}
    stack = [vertices[0]]
    while stack:
        current = stack.pop()
        for neighbor in adjacency[current]:
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    return len(seen) == len(vertices)


def _brute_force_articulation_points(vertices: list, edges: list[tuple]) -> set:
    result = set()
    for v in vertices:
        remaining_vertices = [x for x in vertices if x != v]
        remaining_edges = [(a, b) for a, b in edges if a != v and b != v]
        if remaining_vertices and not _is_connected(remaining_vertices, remaining_edges):
            result.add(v)
    return result


def _brute_force_bridges(vertices: list, edges: list[tuple]) -> set:
    result = set()
    for i, (u, v) in enumerate(edges):
        remaining_edges = edges[:i] + edges[i + 1:]
        if not _is_connected(vertices, remaining_edges):
            result.add(tuple(sorted((u, v))))
    return result


class TestKnownExamples:
    def test_a_path_graph_every_internal_vertex_is_an_articulation_point(self):
        vertices = [0, 1, 2, 3]
        edges = [(0, 1), (1, 2), (2, 3)]
        assert find_articulation_points(vertices, edges) == {1, 2}

    def test_a_path_graph_every_edge_is_a_bridge(self):
        vertices = [0, 1, 2, 3]
        edges = [(0, 1), (1, 2), (2, 3)]
        bridges = {tuple(sorted(e)) for e in find_bridges(vertices, edges)}
        assert bridges == {(0, 1), (1, 2), (2, 3)}

    def test_two_triangles_joined_by_a_single_edge(self):
        vertices = [0, 1, 2, 3, 4, 5]
        edges = [(0, 1), (1, 2), (2, 0), (3, 4), (4, 5), (5, 3), (2, 3)]
        assert find_articulation_points(vertices, edges) == {2, 3}
        bridges = {tuple(sorted(e)) for e in find_bridges(vertices, edges)}
        assert bridges == {(2, 3)}

    def test_a_single_cycle_has_no_articulation_points_or_bridges(self):
        vertices = [0, 1, 2, 3]
        edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
        assert find_articulation_points(vertices, edges) == set()
        assert find_bridges(vertices, edges) == []


class TestRandomStressAgainstBruteForceRemoval:
    def test_many_random_connected_graphs_match_a_brute_force_removal_check(self):
        """The core correctness property: both articulation points
        and bridges must exactly match a brute-force reference that
        actually removes each vertex (or edge) and checks
        connectivity directly - confirming the single-pass DFS
        discovery-time/low-link computation never misses or
        falsely reports a cut vertex or bridge."""
        rng = random.Random(1)
        checked = 0
        while checked < 150:
            n = rng.randint(2, 8)
            vertices = list(range(n))
            all_pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
            rng.shuffle(all_pairs)
            num_edges = rng.randint(n - 1, len(all_pairs))
            edges = all_pairs[:num_edges]
            if not _is_connected(vertices, edges):
                continue

            expected_articulation_points = _brute_force_articulation_points(vertices, edges)
            assert find_articulation_points(vertices, edges) == expected_articulation_points

            expected_bridges = _brute_force_bridges(vertices, edges)
            got_bridges = {tuple(sorted(e)) for e in find_bridges(vertices, edges)}
            assert got_bridges == expected_bridges

            checked += 1
