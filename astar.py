"""
astar.py  -  Member 3: Informed Search (A* Search)

Signature (agreed by the team):  astar(G, start, goal)
Returns: (path, distance_m, explored, time_ms)
    path       : list of node ids from start to goal ([] if no path)
    distance_m : total length of the path in meters (None if no path)
    explored   : number of nodes expanded (popped from the priority queue)
    time_ms    : execution time in milliseconds
"""
import heapq
import math
import time

from data_loader import get_neighbors   # Member 1's transition model

EARTH_RADIUS_M = 6_371_000.0


def haversine_m(G, node_a, node_b):
    """Admissible heuristic: great-circle distance in meters between two nodes."""
    lat1 = math.radians(float(G.nodes[node_a]["y"]))
    lon1 = math.radians(float(G.nodes[node_a]["x"]))
    lat2 = math.radians(float(G.nodes[node_b]["y"]))
    lon2 = math.radians(float(G.nodes[node_b]["x"]))

    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = (
        math.sin(dlat / 2.0) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2.0) ** 2
    )
    return 2.0 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def _build_path(parent, goal):
    """Walk back from goal to start using the parent dict."""
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = parent[node]
    path.reverse()
    return path


def astar(G, start, goal):
    """Find the shortest path from start to goal using A* with Haversine heuristic."""
    t0 = time.perf_counter()

    if start == goal:
        time_ms = (time.perf_counter() - t0) * 1000
        return [start], 0.0, 1, time_ms

    # Priority queue entries: (f_score, g_score, tie_breaker, node)
    h_start = haversine_m(G, start, goal)
    pq = [(h_start, 0.0, 0, start)]
    counter = 1

    g_score = {start: 0.0}
    parent = {start: None}
    closed = set()
    explored = 0

    while pq:
        _, current_g, _, current = heapq.heappop(pq)

        if current in closed:
            continue
        closed.add(current)
        explored += 1

        if current == goal:
            path = _build_path(parent, goal)
            time_ms = (time.perf_counter() - t0) * 1000
            return path, current_g, explored, time_ms

        for nxt, edge_cost in get_neighbors(G, current):
            if nxt in closed:
                continue
            tentative_g = current_g + edge_cost
            if tentative_g < g_score.get(nxt, float("inf")):
                g_score[nxt] = tentative_g
                parent[nxt] = current
                f_score = tentative_g + haversine_m(G, nxt, goal)
                heapq.heappush(pq, (f_score, tentative_g, counter, nxt))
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
        path, dist, explored, t = astar(G, nodes[i], nodes[j])
        print(f"{names[i]} -> {names[j]}")
        if dist is not None:
            print(
                f"  nodes in path: {len(path)} | distance: {dist:.0f} m | "
                f"explored: {explored} | time: {t:.1f} ms"
            )
        else:
            print(f"  No path found | explored: {explored} | time: {t:.1f} ms")
