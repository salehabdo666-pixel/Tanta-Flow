"""
dfs.py  -  Member 2: Uninformed Search (DFS)

Signature (agreed by the team):  dfs(G, start, goal)
Returns: (path, distance_m, explored, time_ms)
    path       : list of node ids from start to goal ([] if no path)
    distance_m : total length of the path in meters (None if no path)
    explored   : number of nodes expanded (popped from the stack)
    time_ms    : execution time in milliseconds

Iterative (explicit stack) on purpose: the road graph has ~20,000 nodes,
so recursion would hit Python's RecursionError.
"""
import time

from data_loader import get_neighbors   # Member 1's transition model


def _build_path(parent, goal):
    """Walk back from goal to start using the parent dict."""
    path, distance = [], 0.0
    node = goal
    while node is not None:
        path.append(node)
        prev, cost = parent[node]
        distance += cost
        node = prev
    path.reverse()
    return path, distance


def dfs(G, start, goal):
    t0 = time.perf_counter()

    stack = [(start, None, 0.0)]         # LIFO stack of (node, parent, edge cost)
    parent = {}                          # node -> (previous node, edge cost); also acts as 'visited'
    explored = 0

    while stack:
        current, prev, cost = stack.pop()
        if current in parent:            # already visited
            continue
        parent[current] = (prev, cost)
        explored += 1

        if current == goal:
            path, distance = _build_path(parent, goal)
            time_ms = (time.perf_counter() - t0) * 1000
            return path, distance, explored, time_ms

        for nxt, c in get_neighbors(G, current):
            if nxt not in parent:
                stack.append((nxt, current, c))

    time_ms = (time.perf_counter() - t0) * 1000
    return [], None, explored, time_ms   # goal not reachable


if __name__ == "__main__":
    from data_loader import load_graph, load_stops

    G = load_graph()
    stops = load_stops()
    nodes = [int(n) for n in stops["node_id"]]
    names = list(stops["stop_name"])

    # test on a few pairs of stops
    for i, j in [(0, 6), (1, 4), (2, 5)]:
        path, dist, explored, t = dfs(G, nodes[i], nodes[j])
        print(f"{names[i]} -> {names[j]}")
        print(f"  nodes in path: {len(path)} | distance: {dist:.0f} m | "
              f"explored: {explored} | time: {t:.1f} ms")