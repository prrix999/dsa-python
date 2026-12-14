import random

import pytest

from dsa.graph import INFINITY, Graph


@pytest.fixture
def roads():
    """The weighted graph drawn at the top of graph.py."""
    g = Graph()
    g.add_edge("A", "B", 4)
    g.add_edge("A", "C", 1)
    g.add_edge("B", "C", 2)
    g.add_edge("B", "D", 5)
    g.add_edge("C", "D", 8)
    return g


@pytest.fixture
def tree_like():
    #        1
    #      / | \
    #     2  3  4
    #    / \     \
    #   5   6     7
    g = Graph()
    for u, v in [(1, 2), (1, 3), (1, 4), (2, 5), (2, 6), (4, 7)]:
        g.add_edge(u, v)
    return g


# ---------- building ----------

def test_vertices_and_edges(roads):
    assert roads.vertices() == ["A", "B", "C", "D"]
    assert len(roads) == 4
    assert roads.has_edge("A", "B") and roads.has_edge("B", "A")  # undirected
    assert not roads.has_edge("A", "D")
    assert roads.neighbors("B") == [("A", 4), ("C", 2), ("D", 5)]
    with pytest.raises(KeyError):
        roads.neighbors("Z")


def test_directed_edges_go_one_way():
    g = Graph(directed=True)
    g.add_edge("x", "y")
    assert g.has_edge("x", "y")
    assert not g.has_edge("y", "x")


def test_readding_edge_updates_weight(roads):
    roads.add_edge("A", "B", 10)
    assert roads.neighbors("A") == [("B", 10), ("C", 1)]
    assert ("A", 10) in roads.neighbors("B")


def test_isolated_vertex():
    g = Graph()
    g.add_vertex("lonely")
    assert g.bfs("lonely") == ["lonely"]
    assert g.dfs("lonely") == ["lonely"]


# ---------- BFS ----------

def test_bfs_goes_level_by_level(tree_like):
    assert tree_like.bfs(1) == [1, 2, 3, 4, 5, 6, 7]


def test_bfs_only_reaches_connected_part(tree_like):
    tree_like.add_edge(100, 101)
    assert 100 not in tree_like.bfs(1)
    assert tree_like.bfs(100) == [100, 101]


def test_bfs_shortest_path_counts_edges(roads):
    # fewest edges A -> D is 2 hops (A-B-D), even though it isn't the cheapest
    assert roads.bfs_shortest_path("A", "D") == ["A", "B", "D"]
    assert roads.bfs_shortest_path("A", "A") == ["A"]
    roads.add_vertex("Z")
    assert roads.bfs_shortest_path("A", "Z") is None


def test_unknown_start_vertex(roads):
    with pytest.raises(KeyError):
        roads.bfs("nope")
    with pytest.raises(KeyError):
        roads.dfs("nope")
    with pytest.raises(KeyError):
        roads.dijkstra("nope")


# ---------- DFS ----------

def test_dfs_goes_deep_first(tree_like):
    assert tree_like.dfs(1) == [1, 2, 5, 6, 3, 4, 7]


def test_dfs_matches_recursive_version_on_random_graphs():
    def recursive_dfs(g, v, seen, out):
        seen.add(v)
        out.append(v)
        for n, _ in g.neighbors(v):
            if n not in seen:
                recursive_dfs(g, n, seen, out)
        return out

    random.seed(6)
    for _ in range(30):
        g = Graph(directed=random.random() < 0.5)
        for v in range(15):
            g.add_vertex(v)
        for _ in range(30):
            g.add_edge(random.randrange(15), random.randrange(15))
        assert g.dfs(0) == recursive_dfs(g, 0, set(), [])


def test_dfs_on_long_chain_does_not_hit_recursion_limit():
    g = Graph()
    for i in range(5000):
        g.add_edge(i, i + 1)
    assert len(g.dfs(0)) == 5001


def test_has_cycle():
    g = Graph(directed=True)
    g.add_edge("a", "b")
    g.add_edge("b", "c")
    g.add_edge("a", "c")  # a diamond-ish shape, still no cycle
    assert not g.has_cycle()
    g.add_edge("c", "a")
    assert g.has_cycle()
    with pytest.raises(ValueError):
        Graph().has_cycle()


def test_self_loop_is_a_cycle():
    g = Graph(directed=True)
    g.add_edge(1, 1)
    assert g.has_cycle()


# ---------- Dijkstra ----------

def test_dijkstra_distances(roads):
    dist, _ = roads.dijkstra("A")
    assert (dist["A"], dist["B"], dist["C"], dist["D"]) == (0, 3, 1, 8)


def test_shortest_path(roads):
    assert roads.shortest_path("A", "D") == (8, ["A", "C", "B", "D"])
    assert roads.shortest_path("A", "A") == (0, ["A"])


def test_unreachable_is_infinity(roads):
    roads.add_vertex("island")
    dist, _ = roads.dijkstra("A")
    assert dist["island"] == INFINITY
    assert roads.shortest_path("A", "island") == (INFINITY, None)


def test_negative_weight_rejected():
    g = Graph(directed=True)
    g.add_edge("a", "b", -1)
    with pytest.raises(ValueError):
        g.dijkstra("a")


def test_dijkstra_matches_bellman_ford_on_random_graphs():
    """Compare with a slow but simple algorithm that is obviously correct."""

    def bellman_ford(g, start):
        dist = {v: INFINITY for v in g.vertices()}
        dist[start] = 0
        for _ in range(len(g)):
            for u in g.vertices():
                for v, w in g.neighbors(u):
                    if dist[u] + w < dist[v]:
                        dist[v] = dist[u] + w
        return dist

    random.seed(7)
    for _ in range(40):
        g = Graph(directed=random.random() < 0.5)
        for v in range(12):
            g.add_vertex(v)
        for _ in range(25):
            g.add_edge(random.randrange(12), random.randrange(12), random.randint(0, 20))
        dist, _ = g.dijkstra(0)
        expected = bellman_ford(g, 0)
        for v in g.vertices():
            assert dist[v] == expected[v]


def test_network_delay_time():
    """LeetCode 743 style: time for a signal from k to reach every node, or -1."""

    def network_delay_time(times, n, k):
        g = Graph(directed=True)
        for node in range(1, n + 1):
            g.add_vertex(node)
        for u, v, w in times:
            g.add_edge(u, v, w)
        dist, _ = g.dijkstra(k)
        worst = max(dist[node] for node in range(1, n + 1))
        return -1 if worst == INFINITY else worst

    assert network_delay_time([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2) == 2
    assert network_delay_time([[1, 2, 1]], 2, 2) == -1
