"""Topic 5: Graph with BFS, DFS and Dijkstra.

A graph is a set of points (vertices) joined by lines (edges). Think of cities
and roads. Edges can be one-way (directed) or two-way (undirected), and can
have a weight (like the length of a road).

We store it as an *adjacency list*: for every vertex, a list of its
neighbours and the weight of the edge to each one.

    A ---4--- B          A: [(B, 4), (C, 1)]
    |       / |          B: [(A, 4), (C, 2), (D, 5)]
    1     2   5          C: [(A, 1), (B, 2), (D, 8)]
    |   /     |          D: [(B, 5), (C, 8)]
    C ---8--- D

    Cheapest A -> D is A-C-B-D = 1 + 2 + 5 = 8 (not A-B-D = 9, not A-C-D = 9).

Built entirely from our own pieces:
  - HashMap  : vertex -> its neighbour list
  - LinkedList: the neighbour list itself, holding (neighbour, weight) pairs
  - Queue    : drives BFS
  - Stack    : drives DFS
  - PriorityQueue (min-heap): drives Dijkstra
Results (visit orders, paths) are handed back as plain Python lists so they
are easy to print.

V = number of vertices, E = number of edges.
"""

from dsa.hash_map import HashMap
from dsa.heap import PriorityQueue
from dsa.linked_list_stack_queue import LinkedList, Queue, Stack

INFINITY = float("inf")


class Graph:
    def __init__(self, directed=False):
        self.directed = directed
        self._adjacency = HashMap()  # vertex -> LinkedList of (neighbour, weight)
        self._order = LinkedList()  # vertices in the order they were added

    # ---------- building the graph ----------

    def add_vertex(self, vertex):
        """Add a vertex with no edges (does nothing if it already exists). O(1)."""
        if vertex not in self._adjacency:
            self._adjacency[vertex] = LinkedList()
            self._order.append(vertex)

    def add_edge(self, u, v, weight=1):
        """Connect u to v (and v to u if undirected). Re-adding updates the weight.

        Average O(degree of u) because we check for an existing edge first.
        """
        self.add_vertex(u)
        self.add_vertex(v)
        self._set_edge(u, v, weight)
        if not self.directed:
            self._set_edge(v, u, weight)

    def _set_edge(self, u, v, weight):
        node = self._adjacency[u].head
        while node is not None:  # edge already there? just change its weight
            if node.value[0] == v:
                node.value = (v, weight)
                return
            node = node.next
        self._adjacency[u].append((v, weight))

    # ---------- asking about the graph ----------

    def has_vertex(self, vertex):
        return vertex in self._adjacency

    def has_edge(self, u, v):
        if u not in self._adjacency:
            return False
        return any(neighbour == v for neighbour, _ in self._adjacency[u])

    def vertices(self):
        return self._order.to_list()

    def neighbors(self, vertex):
        """List of (neighbour, weight) pairs, in the order the edges were added."""
        if vertex not in self._adjacency:
            raise KeyError(vertex)
        return self._adjacency[vertex].to_list()

    def __len__(self):
        return len(self._order)

    def _require(self, vertex):
        if vertex not in self._adjacency:
            raise KeyError(f"vertex {vertex!r} is not in the graph")

    # ---------- Breadth-First Search ----------

    def bfs(self, start):
        """Visit vertices in "rings": start, then all 1 edge away, then 2 away...

        Like ripples in a pond. A queue makes this work: vertices discovered
        first are explored first. Because of the ring order, BFS finds the path
        with the FEWEST EDGES in an unweighted graph.

        Time O(V + E): each vertex is queued once, each edge is looked at once
        (twice if undirected). Space O(V) for the queue and visited set.
        """
        self._require(start)
        order = []
        visited = HashMap()  # used as a set: vertex -> True
        queue = Queue()
        visited[start] = True  # mark when *added*, so nothing is queued twice
        queue.enqueue(start)
        while not queue.is_empty():
            vertex = queue.dequeue()
            order.append(vertex)
            for neighbour, _ in self._adjacency[vertex]:
                if neighbour not in visited:
                    visited[neighbour] = True
                    queue.enqueue(neighbour)
        return order

    def bfs_shortest_path(self, start, goal):
        """Path with the fewest edges from start to goal (ignores weights), or None."""
        self._require(start)
        self._require(goal)
        came_from = HashMap()  # vertex -> the vertex we reached it from
        came_from[start] = None
        queue = Queue()
        queue.enqueue(start)
        while not queue.is_empty():
            vertex = queue.dequeue()
            if vertex == goal:
                return _build_path(came_from, goal)
            for neighbour, _ in self._adjacency[vertex]:
                if neighbour not in came_from:
                    came_from[neighbour] = vertex
                    queue.enqueue(neighbour)
        return None

    # ---------- Depth-First Search ----------

    def dfs(self, start):
        """Go as deep as possible down one path, then back up and try the next.

        Like exploring a maze with one hand on the wall. A stack makes this
        work: the vertex discovered most recently is explored first. This gives
        the same order as the usual recursive version, but can't hit Python's
        recursion limit on big graphs.

        Time O(V + E), space O(V).
        """
        self._require(start)
        order = []
        visited = HashMap()
        stack = Stack()
        stack.push(start)
        while not stack.is_empty():
            vertex = stack.pop()
            if vertex in visited:
                continue  # it got pushed twice; we've already handled it
            visited[vertex] = True
            order.append(vertex)
            # We want to visit the FIRST neighbour next, so it must end up on
            # top of the stack: push neighbours in reverse order. Pouring them
            # through a temporary stack reverses them.
            reverse_helper = Stack()
            for neighbour, _ in self._adjacency[vertex]:
                if neighbour not in visited:
                    reverse_helper.push(neighbour)
            while not reverse_helper.is_empty():
                stack.push(reverse_helper.pop())
        return order

    def has_cycle(self):
        """Does a directed graph contain a cycle? (DFS with three colours.)

        white = not seen, grey = on the current path, black = fully done.
        Meeting a grey vertex again means we walked in a loop.
        Time O(V + E).
        """
        if not self.directed:
            raise ValueError("has_cycle is written for directed graphs")
        WHITE, GREY, BLACK = 0, 1, 2
        colour = HashMap()
        for v in self._order:
            colour[v] = WHITE
        for source in self._order:
            if colour[source] != WHITE:
                continue
            # Each stack item is (vertex, are_we_leaving_it).
            stack = Stack()
            stack.push((source, False))
            while not stack.is_empty():
                vertex, leaving = stack.pop()
                if leaving:
                    colour[vertex] = BLACK
                    continue
                if colour[vertex] != WHITE:
                    continue
                colour[vertex] = GREY
                stack.push((vertex, True))  # come back here after the children
                for neighbour, _ in self._adjacency[vertex]:
                    if colour[neighbour] == GREY:
                        return True
                    if colour[neighbour] == WHITE:
                        stack.push((neighbour, False))
        return False

    # ---------- Dijkstra's shortest paths ----------

    def dijkstra(self, start):
        """Cheapest total weight from `start` to every vertex.

        Returns (distances, previous), both HashMaps:
          distances[v] = cheapest cost to reach v (INFINITY if unreachable)
          previous[v]  = the vertex just before v on that cheapest path

        How it works, in plain words:
          1. Everyone starts at distance infinity, except start = 0.
          2. Repeatedly take the *closest not-yet-finished* vertex (the priority
             queue hands it to us), and mark it finished: no cheaper way to it
             can exist, because every other route already costs at least as
             much and weights are never negative.
          3. "Relax" its edges: if going through it to a neighbour is cheaper
             than what we knew, update the neighbour and push it into the queue.

        Only works with non-negative weights (use Bellman-Ford otherwise).
        Time O((V + E) log V) with a binary heap. Space O(V + E).
        """
        self._require(start)
        distances = HashMap()
        previous = HashMap()
        for v in self._order:
            distances[v] = INFINITY
            previous[v] = None
        distances[start] = 0

        finished = HashMap()
        queue = PriorityQueue()
        queue.push(start, 0)
        while not queue.is_empty():
            dist, vertex = queue.pop_with_priority()
            if vertex in finished:
                continue  # an old, out-of-date entry; skip it ("lazy deletion")
            finished[vertex] = True
            for neighbour, weight in self._adjacency[vertex]:
                if weight < 0:
                    raise ValueError("Dijkstra does not work with negative edge weights")
                new_dist = dist + weight
                if new_dist < distances[neighbour]:
                    distances[neighbour] = new_dist
                    previous[neighbour] = vertex
                    queue.push(neighbour, new_dist)
        return distances, previous

    def shortest_path(self, start, goal):
        """(total_cost, [start, ..., goal]) using Dijkstra, or (INFINITY, None)."""
        self._require(goal)
        distances, previous = self.dijkstra(start)
        if distances[goal] == INFINITY:
            return INFINITY, None
        return distances[goal], _build_path(previous, goal)


def _build_path(came_from, goal):
    """Follow the "came from" arrows back from goal to start, then flip them.

    The walk back gives goal -> ... -> start, so we push onto a Stack and pop
    to get start -> ... -> goal.
    """
    stack = Stack()
    vertex = goal
    while vertex is not None:
        stack.push(vertex)
        vertex = came_from[vertex]
    path = []
    while not stack.is_empty():
        path.append(stack.pop())
    return path
