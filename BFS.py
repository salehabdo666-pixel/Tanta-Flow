"""
bfs.py  -  Member 2: Uninformed Search (BFS)

Signature (agreed by the team):  bfs(G, start, goal)
Returns: (path, distance_m, explored, time_ms)
    path       : list of node ids from start to goal ([] if no path)
    distance_m : total length of the path in meters (None if no path)
    explored   : number of nodes expanded (popped from the queue)
    time_ms    : execution time in milliseconds
"""
import time
from collections import deque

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


def bfs(G, start, goal):
    t0 = time.perf_counter()

    queue = deque([start])               # FIFO queue (the frontier)
    parent = {start: (None, 0.0)}        # node -> (previous node, edge cost); also acts as 'visited'
    explored = 0

    while queue:
        current = queue.popleft()
        explored += 1

        if current == goal:
            path, distance = _build_path(parent, goal)
            time_ms = (time.perf_counter() - t0) * 1000
            return path, distance, explored, time_ms

        for nxt, cost in get_neighbors(G, current):
            if nxt not in parent:        # not visited yet
                parent[nxt] = (current, cost)
                queue.append(nxt)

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
        path, dist, explored, t = bfs(G, nodes[i], nodes[j])
        print(f"{names[i]} -> {names[j]}")
        print(f"  nodes in path: {len(path)} | distance: {dist:.0f} m | "
              f"explored: {explored} | time: {t:.1f} ms")