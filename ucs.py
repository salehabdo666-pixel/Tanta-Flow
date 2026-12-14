"""
ucs.py  -  Member 4: Uninformed Search (Uniform Cost Search)

Signature (agreed by the team):  ucs(G, start, goal)
Returns: (path, distance_m, explored, time_ms)
    path       : list of node ids from start to goal ([] if no path)
    distance_m : total length of the path in meters (None if no path)
    explored   : number of nodes expanded (popped from the priority queue)
    time_ms    : execution time in milliseconds
"""
import heapq
import time

from data_loader import get_neighbors   # Member 1's transition model


def _build_path(parent, goal):
    """Walk back from goal to start using the parent dict."""
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def ucs(G, start, goal):
    """Find the minimum-cost path from start to goal using Uniform Cost Search."""
    t0 = time.perf_counter()

    if start == goal:
        time_ms = (time.perf_counter() - t0) * 1000
        return [start], 0.0, 1, time_ms

    # Priority queue entries: (cumulative_cost, tie_breaker, node)
    pq = [(0.0, 0, start)]
    counter = 1

    best_cost = {start: 0.0}
    parent = {start: None}
    closed = set()
    explored = 0

    while pq:
        current_cost, _, current = heapq.heappop(pq)

        if current in closed:
            continue
        closed.add(current)
        explored += 1

        if current == goal:
            path = _build_path(parent, goal)
            time_ms = (time.perf_counter() - t0) * 1000
            return path, current_cost, explored, time_ms

        for nxt, edge_cost in get_neighbors(G, current):
            if nxt in closed:
                continue
            new_cost = current_cost + edge_cost
            if new_cost < best_cost.get(nxt, float("inf")):
                best_cost[nxt] = new_cost
                parent[nxt] = current
                heapq.heappush(pq, (new_cost, counter, nxt))
                counter += 1

    time_ms = (time.perf_counter() - t0) * 1000
    return [], None, explored, time_ms


if __name__ == "__main__":
    from data_loader import load_graph, load_stops

    G = load_graph()
    stops = load_stops()
    nodes = [int(n) for n in stops["node_id"]]
    names = list(stops["stop_name"])

    for i, j in [(0, 6), (1, 4), (2, 5)]:
        path, dist, explored, t = ucs(G, nodes[i], nodes[j])
        print(f"{names[i]} -> {names[j]}")
        if dist is not None:
            print(
                f"  nodes in path: {len(path)} | distance: {dist:.0f} m | "
                f"explored: {explored} | time: {t:.1f} ms"
            )
        else:
            print(f"  No path found | explored: {explored} | time: {t:.1f} ms")
