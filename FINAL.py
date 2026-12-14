"""
main.py  -  TantaFlow (all modules merged into one file)

Sections:
  1) Data collection & graph construction   (Member 1)  -> data_loader.py
  2) BFS                                    (Member 2)  -> BFS.py
  3) DFS                                    (Member 2)  -> DFS.py
  4) A* Search                              (Member 3)  -> astar.py
  5) Fare calculation & budget check        (Member 3)  -> fare.py
  6) Uniform Cost Search                    (Member 4)  -> ucs.py
  7) Evaluation & charts                    (Member 4)  -> evaluation.py
  8) Folium map visualization               (Member 4)  -> map_visualization.py
  9) Streamlit UI                           (Member 4)  -> app.py

How to run:
  Streamlit app :  streamlit run main.py
  Build the data:  python main.py --build   (creates stops.csv, graph.graphml, stops_snapped.csv)
  Console tests :  python main.py --test    (runs all 4 algorithms + evaluation + fare samples)

Requirements:
  pip install osmnx folium pandas networkx matplotlib streamlit
"""
import heapq
import math
import os
import sys
import time
from collections import deque

import folium
import matplotlib.pyplot as plt
import networkx as nx
import osmnx as ox
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from ui_theme import get_theme, inject_theme, render_hero, render_sidebar_sticker, render_theme_toggle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAPH_PATH = os.path.join(BASE_DIR, "graph.graphml")
STOPS_SNAPPED_PATH = os.path.join(BASE_DIR, "stops_snapped.csv")


# =====================================================================
# 1) DATA COLLECTION & GRAPH CONSTRUCTION  (data_loader.py)
# =====================================================================
# (name, latitude, longitude) - coordinates taken from Google Maps
STOPS = [
    ("موقف سبرباي الجديد العمومي", 30.820661, 31.004163),
    ("موقف سوق الجملة", 30.792746, 30.981631),
    ("موقف المعرض طنطا", 30.804358, 30.995086),
    ("موقف فيشا سليم", 30.783043, 30.990417),
    ("موقف الجلاء", 30.772120, 31.018707),
    ("موقف شبين الكوم - العجيزي", 30.767914, 30.991566),
    ("محطة قطار طنطا", 30.781334, 30.994211),
]


def collect_stops(path="stops.csv"):
    rows = [
        {"stop_id": i + 1, "stop_name": name, "lat": lat, "lon": lon}
        for i, (name, lat, lon) in enumerate(STOPS)
    ]
    df = pd.DataFrame(rows)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return df


def verify_on_map(df, path="stops_map.html"):
    m = folium.Map(location=[30.78, 31.00], zoom_start=13, tiles=None)

    esri = "https://server.arcgisonline.com/ArcGIS/rest/services/{}/MapServer/tile/{{z}}/{{y}}/{{x}}"
    layers = [
        ("شوارع | Streets (Esri)", "World_Street_Map", True),
        ("أقمار صناعية | Satellite (Esri)", "World_Imagery", False),
    ]
    for name, service, visible in layers:
        folium.TileLayer(
            tiles=esri.format(service),
            attr="Tiles © Esri",
            name=name,
            show=visible,
            max_zoom=19,
        ).add_to(m)

    for _, r in df.dropna(subset=["lat", "lon"]).iterrows():
        folium.Marker(
            [r.lat, r.lon],
            popup=f"{int(r.stop_id)}. {r.stop_name}",
            tooltip=r.stop_name,
            icon=folium.Icon(color="red", icon="bus", prefix="fa"),
        ).add_to(m)

    m.fit_bounds(df[["lat", "lon"]].values.tolist())
    folium.LayerControl().add_to(m)
    m.save(path)


def build_graph(df, path="graph.graphml"):
    # Nodes = intersections, Edges = road segments, weight = 'length' (meters)
    center = (df["lat"].mean(), df["lon"].mean())
    G = ox.graph_from_point(center, dist=9000, network_type="drive")
    ox.save_graphml(G, path)
    return G


def snap_stops(G, df, path="stops_snapped.csv"):
    df = df.dropna(subset=["lat", "lon"]).copy()
    nodes, dists = ox.distance.nearest_nodes(
        G, X=df["lon"], Y=df["lat"], return_dist=True
    )
    df["node_id"] = nodes
    df["snap_dist_m"] = dists.round(1)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return df


def build_data():
    """One-time data build (needs internet): stops.csv, graph.graphml, stops_snapped.csv"""
    stops = collect_stops()
    verify_on_map(stops)          # open stops_map.html and check the pins
    G = build_graph(stops)
    snapped = snap_stops(G, stops)
    print(f"Nodes: {G.number_of_nodes()} | Edges: {G.number_of_edges()}")
    print(snapped[["stop_name", "node_id", "snap_dist_m"]])


# ---------- Helpers for the search algorithms ----------
def load_graph(path=GRAPH_PATH):
    return ox.load_graphml(path)


def load_stops(path=STOPS_SNAPPED_PATH):
    return pd.read_csv(path)


def get_neighbors(G, node):
    """Actions / Transition model: [(next_node, cost_in_meters), ...]"""
    result = []
    for nxt in G.successors(node):
        cost = min(d.get("length", 0) for d in G[node][nxt].values())
        result.append((nxt, cost))
    return result


# =====================================================================
# 2) BFS  (BFS.py)
# Returns: (path, distance_m, explored, time_ms)
# =====================================================================
def _build_path_with_cost(parent, goal):
    """Walk back from goal to start; parent[node] = (previous node, edge cost)."""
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
    parent = {start: (None, 0.0)}        # node -> (previous node, edge cost); also 'visited'
    explored = 0

    while queue:
        current = queue.popleft()
        explored += 1

        if current == goal:
            path, distance = _build_path_with_cost(parent, goal)
            time_ms = (time.perf_counter() - t0) * 1000
            return path, distance, explored, time_ms

        for nxt, cost in get_neighbors(G, current):
            if nxt not in parent:        # not visited yet
                parent[nxt] = (current, cost)
                queue.append(nxt)

    time_ms = (time.perf_counter() - t0) * 1000
    return [], None, explored, time_ms   # goal not reachable


# =====================================================================
# 3) DFS  (DFS.py)
# Iterative (explicit stack): the graph has ~20,000 nodes, recursion would
# hit Python's RecursionError.
# =====================================================================
def dfs(G, start, goal):
    t0 = time.perf_counter()

    stack = [(start, None, 0.0)]         # LIFO stack of (node, parent, edge cost)
    parent = {}                          # node -> (previous node, edge cost); also 'visited'
    explored = 0

    while stack:
        current, prev, cost = stack.pop()
        if current in parent:            # already visited
            continue
        parent[current] = (prev, cost)
        explored += 1

        if current == goal:
            path, distance = _build_path_with_cost(parent, goal)
            time_ms = (time.perf_counter() - t0) * 1000
            return path, distance, explored, time_ms

        for nxt, c in get_neighbors(G, current):
            if nxt not in parent:
                stack.append((nxt, current, c))

    time_ms = (time.perf_counter() - t0) * 1000
    return [], None, explored, time_ms   # goal not reachable


# =====================================================================
# 4) A* SEARCH  (astar.py)
# =====================================================================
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


def _build_path_simple(parent, goal):
    """Walk back from goal to start; parent[node] = previous node."""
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
            path = _build_path_simple(parent, goal)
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


# =====================================================================
# 5) FARE CALCULATION & BUDGET VALIDATION  (fare.py)
# =====================================================================
DEFAULT_BASE_FARE_EGP = 5.0
DEFAULT_PER_KM_RATE_EGP = 2.5


def calculate_fare(
    distance_m,
    base_fare=DEFAULT_BASE_FARE_EGP,
    per_km_rate=DEFAULT_PER_KM_RATE_EGP,
):
    """Total fare in EGP from path distance in meters (None if no valid path)."""
    if distance_m is None:
        return None
    distance_km = distance_m / 1000.0
    fare = base_fare + (distance_km * per_km_rate)
    return round(fare, 2)


def check_budget(fare, budget):
    """
    Check if the fare is within the user's budget.
    Returns dict: allowed, status, fare, budget, difference (budget - fare).
    """
    if fare is None:
        return {
            "allowed": False,
            "status": "غير متاح",
            "fare": None,
            "budget": float(budget),
            "difference": None,
        }

    budget_val = float(budget)
    diff = round(budget_val - fare, 2)
    allowed = fare <= budget_val
    return {
        "allowed": allowed,
        "status": "مسموح" if allowed else "غير مسموح",
        "fare": fare,
        "budget": budget_val,
        "difference": diff,
    }


def evaluate_trip_fare(
    distance_m,
    budget,
    base_fare=DEFAULT_BASE_FARE_EGP,
    per_km_rate=DEFAULT_PER_KM_RATE_EGP,
):
    """Convenience helper combining fare calculation and budget validation."""
    fare = calculate_fare(distance_m, base_fare=base_fare, per_km_rate=per_km_rate)
    return check_budget(fare, budget)


# =====================================================================
# 6) UNIFORM COST SEARCH  (ucs.py)
# =====================================================================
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
            path = _build_path_simple(parent, goal)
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


# =====================================================================
# 7) EVALUATION & CHARTS  (evaluation.py)
# =====================================================================
ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "UCS": ucs,
    "A*": astar,
}


def evaluate_pair(G, start_node, goal_node, start_name="", goal_name=""):
    """Run all 4 algorithms on one (start, goal) pair. Returns (results_df, paths_by_algo)."""
    rows = []
    paths = {}

    for algo_name, algo_fn in ALGORITHMS.items():
        path, dist_m, explored, time_ms = algo_fn(G, start_node, goal_node)
        paths[algo_name] = path
        rows.append(
            {
                "algorithm": algo_name,
                "start": start_name or str(start_node),
                "goal": goal_name or str(goal_node),
                "path_nodes": len(path),
                "distance_m": round(dist_m, 2) if dist_m is not None else None,
                "explored": explored,
                "time_ms": round(time_ms, 2),
                "found": dist_m is not None,
            }
        )

    return pd.DataFrame(rows), paths


def evaluate_multiple_pairs(G, stops_df, pairs=None):
    """Run all 4 algorithms across multiple stop index pairs."""
    nodes = [int(n) for n in stops_df["node_id"]]
    names = list(stops_df["stop_name"])

    if pairs is None:
        pairs = [(0, 6), (1, 4), (2, 5), (0, 4), (3, 6)]
        pairs = [(i, j) for i, j in pairs if i < len(nodes) and j < len(nodes)]

    frames = []
    for i, j in pairs:
        df_pair, _ = evaluate_pair(
            G, nodes[i], nodes[j], start_name=names[i], goal_name=names[j]
        )
        df_pair["pair"] = f"{names[i]} -> {names[j]}"
        frames.append(df_pair)

    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def analyze_results(df):
    """High-level insights: shortest_algo, fastest_algo, heuristic_reduction_pct, summary."""
    valid = df[df["found"]].copy()
    if valid.empty:
        return {
            "shortest_algo": None,
            "fastest_algo": None,
            "heuristic_reduction_pct": None,
            "summary": pd.DataFrame(),
        }

    summary = (
        valid.groupby("algorithm", as_index=False)
        .agg(
            avg_distance_m=("distance_m", "mean"),
            avg_explored=("explored", "mean"),
            avg_time_ms=("time_ms", "mean"),
            avg_path_nodes=("path_nodes", "mean"),
        )
        .round(2)
    )

    # Keep consistent algorithm ordering
    order = {name: idx for idx, name in enumerate(ALGORITHMS.keys())}
    summary["_order"] = summary["algorithm"].map(order)
    summary = summary.sort_values("_order").drop(columns=["_order"]).reset_index(drop=True)

    min_dist = summary["avg_distance_m"].min()
    shortest_algo = " & ".join(
        summary.loc[summary["avg_distance_m"] == min_dist, "algorithm"].tolist()
    )

    min_time = summary["avg_time_ms"].min()
    fastest_algo = " & ".join(
        summary.loc[summary["avg_time_ms"] == min_time, "algorithm"].tolist()
    )

    ucs_row = summary[summary["algorithm"] == "UCS"]
    astar_row = summary[summary["algorithm"] == "A*"]
    reduction_pct = None
    if not ucs_row.empty and not astar_row.empty:
        ucs_exp = float(ucs_row["avg_explored"].iloc[0])
        astar_exp = float(astar_row["avg_explored"].iloc[0])
        if ucs_exp > 0:
            reduction_pct = round(((ucs_exp - astar_exp) / ucs_exp) * 100.0, 1)

    return {
        "shortest_algo": shortest_algo,
        "fastest_algo": fastest_algo,
        "heuristic_reduction_pct": reduction_pct,
        "summary": summary,
    }


def plot_comparison(df, save_path=None, dark_mode=False):
    """3-panel Matplotlib figure: Distance, Explored Nodes, Execution Time."""
    analysis = analyze_results(df)
    summary = analysis["summary"]
    if not summary.empty:
        summary["avg_distance_km"] = (summary["avg_distance_m"] / 1000).round(2)

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    colors = ["#3b82f6", "#f59e0b", "#10b981", "#8b5cf6"]

    if dark_mode:
        fig.patch.set_facecolor("#122647")

    metrics = [
        ("avg_distance_km", "Total Distance (km)", "Distance Comparison"),
        ("avg_explored", "Explored Nodes", "Nodes Explored"),
        ("avg_time_ms", "Algorithm Compute Time (ms)", "Compute Time"),
    ]

    for ax, (col, ylabel, title) in zip(axes, metrics):
        if dark_mode:
            ax.set_facecolor("#0e1f3b")
            ax.tick_params(colors="#cbd5e1")
            for spine in ax.spines.values():
                spine.set_color("#2a4d85")

        if summary.empty:
            ax.text(
                0.5,
                0.5,
                "No valid paths",
                ha="center",
                va="center",
                color="#e2e8f0" if dark_mode else "#0f172a",
            )
            ax.set_title(title, color="#f8fafc" if dark_mode else "#0f172a")
            continue

        bars = ax.bar(summary["algorithm"], summary[col], color=colors[: len(summary)])
        ax.set_title(title, fontsize=11, fontweight="bold", color="#f8fafc" if dark_mode else "#0f172a")
        ax.set_ylabel(ylabel, color="#cbd5e1" if dark_mode else "#0f172a")
        ax.grid(
            axis="y",
            linestyle="--",
            alpha=0.35 if dark_mode else 0.4,
            color="#3b82f6" if dark_mode else "#b0b0b0",
        )

        for bar in bars:
            val = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                val,
                f"{val:,.1f}",
                ha="center",
                va="bottom",
                fontsize=9,
                color="#f8fafc" if dark_mode else "#0f172a",
            )

    fig.tight_layout()
    if save_path:
        fig.savefig(save_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    return fig


# =====================================================================
# 8) FOLIUM MAP VISUALIZATION  (map_visualization.py)
# =====================================================================
def create_route_map(
    G,
    stops_df,
    path,
    start_node,
    goal_node,
    distance_m=None,
    fare=None,
    algo_name="",
    dark_mode=False,
):
    """Build and return a Folium map with all stops and the computed route."""
    center_lat = float(stops_df["lat"].mean())
    center_lon = float(stops_df["lon"].mean())
    m = folium.Map(location=[center_lat, center_lon], zoom_start=13, tiles=None)

    esri = (
        "https://server.arcgisonline.com/ArcGIS/rest/services/"
        "{}/MapServer/tile/{{z}}/{{y}}/{{x}}"
    )
    layers = [
        ("شوارع | Streets (Esri)", "World_Street_Map", True),
        ("أقمار صناعية | Satellite (Esri)", "World_Imagery", False),
    ]
    for name, service, visible in layers:
        folium.TileLayer(
            tiles=esri.format(service),
            attr="Tiles © Esri",
            name=name,
            show=visible,
            max_zoom=19,
        ).add_to(m)

    # Draw the road path if found
    path_coords = []
    if path:
        path_coords = [
            (float(G.nodes[n]["y"]), float(G.nodes[n]["x"])) for n in path
        ]
        dist_label = f"{distance_m / 1000:.2f} km / كم" if distance_m is not None else "غير متاح | N/A"
        fare_label = f"{fare:.2f} EGP / جنيه" if fare is not None else "غير متاح | N/A"
        tooltip_text = f"{algo_name} | المسافة / Distance: {dist_label} | الأجرة / Fare: {fare_label}"

        folium.PolyLine(
            locations=path_coords,
            color="#93c5fd",
            weight=10,
            opacity=0.45,
        ).add_to(m)
        folium.PolyLine(
            locations=path_coords,
            color="#2563eb",
            weight=5,
            opacity=0.92,
            tooltip=tooltip_text,
        ).add_to(m)

    if dark_mode:
        dark_leaflet_css = """
        <style>
            .leaflet-container { background: #0b1930 !important; }
            .leaflet-popup-content-wrapper, .leaflet-popup-tip {
                background: #122647 !important;
                color: #f8fafc !important;
                border: 1.5px solid #2a4d85 !important;
                box-shadow: 0 8px 24px rgba(3, 9, 23, 0.65) !important;
            }
            .leaflet-popup-close-button { color: #cbd5e1 !important; }
            .leaflet-popup-close-button:hover { color: #ffffff !important; }
            .leaflet-tooltip {
                background: #122647 !important;
                color: #f8fafc !important;
                border: 1px solid #3b82f6 !important;
                box-shadow: 0 4px 12px rgba(3, 9, 23, 0.55) !important;
            }
            .leaflet-tooltip-top:before { border-top-color: #3b82f6 !important; }
            .leaflet-tooltip-bottom:before { border-bottom-color: #3b82f6 !important; }
            .leaflet-tooltip-left:before { border-left-color: #3b82f6 !important; }
            .leaflet-tooltip-right:before { border-right-color: #3b82f6 !important; }
            .leaflet-control-zoom a,
            .leaflet-control-layers,
            .leaflet-control-layers-expanded {
                background: #122647 !important;
                color: #e2e8f0 !important;
                border-color: #2a4d85 !important;
            }
            .leaflet-control-zoom a:hover {
                background: #1a3561 !important;
                color: #ffffff !important;
            }
            .leaflet-control-attribution {
                background: rgba(11, 25, 48, 0.85) !important;
                color: #cbd5e1 !important;
            }
            .leaflet-control-attribution a { color: #7dd3fc !important; }
        </style>
        """
        m.get_root().header.add_child(folium.Element(dark_leaflet_css))

    # Markers for all stops
    for _, r in stops_df.dropna(subset=["lat", "lon"]).iterrows():
        node_id = int(r["node_id"])
        stop_name = r["stop_name"]
        lat, lon = float(r["lat"]), float(r["lon"])

        if start_node is not None and node_id == int(start_node):
            color, icon_name, role = "blue", "play", "البداية | Start"
            badge_bg = "#1e427a" if dark_mode else "#dbeafe"
            badge_fg = "#e0f2fe" if dark_mode else "#1d4ed8"
        elif goal_node is not None and node_id == int(goal_node):
            color, icon_name, role = "darkblue", "flag-checkered", "الوصول | Goal"
            badge_bg = "#2563eb" if dark_mode else "#1e40af"
            badge_fg = "#ffffff"
        else:
            color, icon_name, role = "lightblue", "bus", "موقف | Stop"
            badge_bg = "#1a3561" if dark_mode else "#eff6ff"
            badge_fg = "#7dd3fc" if dark_mode else "#2563eb"

        popup_title_color = "#f8fafc" if dark_mode else "#0f172a"
        popup_html = (
            f"<div style='font-family: Cairo, Tahoma, sans-serif; text-align: right; min-width: 150px;'>"
            f"<div style='font-weight: 700; color: {popup_title_color}; margin-bottom: 4px;'>{stop_name}</div>"
            f"<span style='display: inline-block; background: {badge_bg}; color: {badge_fg}; "
            f"padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600;'>{role}</span>"
            f"</div>"
        )
        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_html, max_width=250),
            tooltip=f"{stop_name} ({role})",
            icon=folium.Icon(color=color, icon=icon_name, prefix="fa"),
        ).add_to(m)

    # Floating summary card when route details are available
    if distance_m is not None:
        fare_str = f"{fare:.2f} EGP / جنيه" if fare is not None else "—"
        algo_str = algo_name or "المسار | Route"
        card_bg = "rgba(14, 31, 59, 0.95)" if dark_mode else "rgba(255, 255, 255, 0.96)"
        card_border = "#3b82f6" if dark_mode else "#bfdbfe"
        card_text = "#e2e8f0" if dark_mode else "#0f172a"
        card_title = "#f8fafc" if dark_mode else "#1e3a8a"
        card_label = "#7dd3fc" if dark_mode else "#1d4ed8"
        card_div = "#1e3a6d" if dark_mode else "#eff6ff"
        info_html = f"""
        <div style="
            position: fixed; bottom: 20px; left: 20px; z-index: 9999;
            background: {card_bg}; padding: 14px 18px;
            border-radius: 16px; border: 1.5px solid {card_border};
            box-shadow: 0 10px 25px rgba(37, 99, 235, 0.22);
            font-family: Cairo, Tahoma, Arial, sans-serif; font-size: 13px;
            color: {card_text}; text-align: left; min-width: 240px;
            backdrop-filter: blur(8px);">
            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px; padding-bottom: 6px; border-bottom: 1px solid {card_div};">
                <span style="display:inline-flex; align-items:center; justify-content:center; width:26px; height:26px; border-radius:8px; background:{card_div}; color:{card_label}; font-weight:700;">🚌</span>
                <span style="font-weight: 700; color: {card_title}; font-size: 13.5px;">ملخص الرحلة | Trip Summary</span>
            </div>
            <div style="margin-bottom: 4px;"><b style="color:{card_label};">الخوارزمية | Algorithm:</b> {algo_str}</div>
            <div style="margin-bottom: 4px;"><b style="color:{card_label};">المسافة | Distance:</b> {distance_m / 1000:.2f} km / كم</div>
            <div><b style="color:{card_label};">الأجرة | Fare:</b> {fare_str}</div>
        </div>
        """
        m.get_root().html.add_child(folium.Element(info_html))

    # Fit bounds to route if available, otherwise to all stops
    if len(path_coords) >= 2:
        m.fit_bounds(path_coords)
    else:
        m.fit_bounds(stops_df[["lat", "lon"]].values.tolist())

    folium.LayerControl().add_to(m)
    return m


# =====================================================================
# 9) STREAMLIT USER INTERFACE  (app.py)
# =====================================================================
def trip_minutes(distance_m, speed_kmh=25):
    """Estimated trip time in minutes (assumed average city speed)."""
    return (distance_m / 1000.0) / speed_kmh * 60.0


@st.cache_resource(show_spinner="جاري تحميل شبكة طرق طنطا...")
def get_graph():
    return load_graph(GRAPH_PATH)


@st.cache_data
def get_stops():
    return load_stops(STOPS_SNAPPED_PATH)


# ---------------------------------------------------------------------
# Quick Mode (simple UI, runs our own A* search behind the scenes)  -  merged from Quick_Mode.py
# ---------------------------------------------------------------------
AVG_SPEED_KMH = 25          # assumed average city speed for the time estimate


# ---------------------------------------------------------------------
# Logic
# ---------------------------------------------------------------------
def find_route(G, start_node, goal_node):
    """Shortest road route using our own A* search. Returns (path, meters) or ([], None)."""
    path, meters, _, _ = astar(G, start_node, goal_node)
    return path, meters


def calc_fare(meters, base_fare=DEFAULT_BASE_FARE_EGP, per_km_rate=DEFAULT_PER_KM_RATE_EGP):
    """Fare in EGP = base fare + km * rate."""
    return round(base_fare + (meters / 1000.0) * per_km_rate, 2)


def quick_check_budget(fare, budget):
    """Returns dict: allowed, status, difference (budget - fare)."""
    diff = round(float(budget) - fare, 2)
    allowed = fare <= float(budget)
    return {"allowed": allowed, "status": "مسموح" if allowed else "غير مسموح", "difference": diff}


def quick_trip_minutes(meters, speed_kmh=AVG_SPEED_KMH):
    """Estimated trip time in minutes."""
    return (meters / 1000.0) / speed_kmh * 60.0


# ---------------------------------------------------------------------
# Map
# ---------------------------------------------------------------------
def create_quick_map(G, stops_df, path, start_node, goal_node, dark_mode=False):
    m = folium.Map(
        location=[float(stops_df["lat"].mean()), float(stops_df["lon"].mean())],
        zoom_start=13,
        tiles=None,
    )
    esri = "https://server.arcgisonline.com/ArcGIS/rest/services/{}/MapServer/tile/{{z}}/{{y}}/{{x}}"
    for name, service, visible in [
        ("شوارع | Streets (Esri)", "World_Street_Map", True),
        ("أقمار صناعية | Satellite (Esri)", "World_Imagery", False),
    ]:
        folium.TileLayer(
            tiles=esri.format(service), attr="Tiles © Esri",
            name=name, show=visible, max_zoom=19,
        ).add_to(m)

    if dark_mode:
        dark_leaflet_css = """
        <style>
            .leaflet-container { background: #0b1930 !important; }
            .leaflet-tooltip {
                background: #122647 !important;
                color: #f8fafc !important;
                border: 1px solid #3b82f6 !important;
            }
            .leaflet-control-zoom a,
            .leaflet-control-layers,
            .leaflet-control-layers-expanded {
                background: #122647 !important;
                color: #e2e8f0 !important;
                border-color: #2a4d85 !important;
            }
            .leaflet-control-attribution {
                background: rgba(11, 25, 48, 0.85) !important;
                color: #cbd5e1 !important;
            }
            .leaflet-control-attribution a { color: #7dd3fc !important; }
        </style>
        """
        m.get_root().header.add_child(folium.Element(dark_leaflet_css))

    coords = [(float(G.nodes[n]["y"]), float(G.nodes[n]["x"])) for n in path] if path else []
    if coords:
        folium.PolyLine(coords, color="#93c5fd", weight=10, opacity=0.45).add_to(m)
        folium.PolyLine(coords, color="#2563eb", weight=5, opacity=0.92).add_to(m)

    for _, r in stops_df.iterrows():
        node_id = int(r["node_id"])
        if node_id == start_node:
            color, icon, role = "blue", "play", "البداية | Start"
        elif node_id == goal_node:
            color, icon, role = "darkblue", "flag-checkered", "الوصول | Goal"
        else:
            color, icon, role = "lightblue", "bus", "موقف | Stop"
        folium.Marker(
            [float(r["lat"]), float(r["lon"])],
            tooltip=f"{r['stop_name']} ({role})",
            icon=folium.Icon(color=color, icon=icon, prefix="fa"),
        ).add_to(m)

    m.fit_bounds(coords if len(coords) >= 2 else stops_df[["lat", "lon"]].values.tolist())
    folium.LayerControl().add_to(m)
    return m


# ---------------------------------------------------------------------
# UI (called from main())
# ---------------------------------------------------------------------
def simple_mode(G, stops_df, stop_names, name_to_node):
    st.caption("خطّط رحلتك بين مواقف طنطا واعرف المسافة والزمن والأجرة | Plan your Tanta bus trip with distance, time & fare")

    with st.sidebar:
        render_sidebar_sticker(
            title="الوضع السريع | Quick Mode",
            subtitle="تخطيط رحلة فوري | Instant Trip Planner",
        )
        st.header("⚙️ إعدادات الرحلة | Trip Settings")
        start_name = st.selectbox("موقف البداية | Start Stop", stop_names, index=None,
                                  placeholder="اختر موقف البداية | Select start stop...")
        goal_name = st.selectbox("موقف الوصول | Goal Stop", stop_names, index=None,
                                 placeholder="اختر موقف الوصول | Select goal stop...")
        budget = st.number_input("الميزانية المتاحة (جنيه) | Budget (EGP)", min_value=0.0, value=15.0, step=1.0)
        with st.expander("إعدادات تسعير الأجرة | Fare Pricing Settings"):
            base_fare = st.number_input("الأجرة الأساسية (جنيه) | Base Fare (EGP)", min_value=0.0,
                                        value=DEFAULT_BASE_FARE_EGP, step=0.5)
            per_km_rate = st.number_input("سعر الكيلومتر الإضافي (جنيه) | Per-km Rate (EGP)", min_value=0.0,
                                          value=DEFAULT_PER_KM_RATE_EGP, step=0.5)
        go = st.button("🚀 احسب الرحلة | Calculate Trip", use_container_width=True, type="primary")

    if go:
        st.session_state["simple_go"] = True

    if not st.session_state.get("simple_go"):
        st.info("👈 اختر موقف البداية والوصول ثم اضغط **احسب الرحلة**. | Select Start & Goal stops, then click **Calculate Trip**.")
        components.html(create_quick_map(G, stops_df, [], -1, -1, dark_mode=(get_theme() == "dark"))._repr_html_(), height=540)
        return

    if start_name is None or goal_name is None:
        st.warning("من فضلك اختر موقف البداية وموقف الوصول أولًا. | Please select Start Stop and Goal Stop first.")
        return

    start_node, goal_node = name_to_node[start_name], name_to_node[goal_name]
    if start_node == goal_node:
        st.error("⚠️ موقف البداية والوصول متطابقان، اختر موقفين مختلفين. | Start and Goal stops cannot be the same.")
        return

    path, meters = find_route(G, start_node, goal_node)
    if meters is None:
        st.error("لم يتم العثور على طريق بين الموقفين. | No route found between the selected stops.")
        return

    fare = calc_fare(meters, base_fare, per_km_rate)
    info = quick_check_budget(fare, budget)

    st.subheader(f"{start_name} ← {goal_name}")
    c1, c2, c3 = st.columns(3)
    c1.metric("المسافة | Distance", f"{meters / 1000:.2f} km / كم")
    c2.metric("الزمن المتوقع | Est. Time", f"≈ {quick_trip_minutes(meters):.0f} min / دقيقة")
    c3.metric("الأجرة | Fare", f"{fare:.2f} EGP", f"{info['status']} ({info['difference']:+.2f} EGP)")

    if info["allowed"]:
        st.success(f"الرحلة مسموح بها ضمن ميزانيتك ({budget:.2f} جنيه). | Trip is within your budget ({budget:.2f} EGP).")
    else:
        st.error(f"الأجرة ({fare:.2f} جنيه) تتجاوز الميزانية ({budget:.2f} جنيه). | Fare ({fare:.2f} EGP) exceeds budget ({budget:.2f} EGP).")

    components.html(create_quick_map(G, stops_df, path, start_node, goal_node, dark_mode=(get_theme() == "dark"))._repr_html_(), height=540)


# ---------------------------------------------------------------------
# Algorithms mode (BFS / DFS / UCS / A*, comparison, charts)
# ---------------------------------------------------------------------
def algorithms_mode(G, stops_df, stop_names, name_to_node):
    st.caption("تطبيق خوارزميات الذكاء الاصطناعي (BFS, DFS, UCS, A*) على شبكة طرق طنطا | AI Search Algorithms on Tanta Road Network")

    # --- Sidebar Controls ---
    with st.sidebar:
        st.header("⚙️ إعدادات الرحلة | Trip Settings")
        start_name = st.selectbox(
            "موقف البداية | Start Stop",
            stop_names,
            index=None,
            placeholder="اختر موقف البداية | Select start stop...",
        )
        goal_name = st.selectbox(
            "موقف الوصول | Goal Stop",
            stop_names,
            index=None,
            placeholder="اختر موقف الوصول | Select goal stop...",
        )

        algo_name = st.selectbox(
            "خوارزمية البحث | Search Algorithm",
            list(ALGORITHMS.keys()),
            index=None,
            placeholder="اختر الخوارزمية | Select algorithm...",
        )
        budget = st.number_input(
            "الميزانية المتاحة (جنيه) | Budget (EGP)", min_value=0.0, value=15.0, step=1.0
        )

        with st.expander("إعدادات تسعير الأجرة | Fare Pricing Settings"):
            base_fare = st.number_input(
                "الأجرة الأساسية (جنيه) | Base Fare (EGP)",
                min_value=0.0,
                value=DEFAULT_BASE_FARE_EGP,
                step=0.5,
            )
            per_km_rate = st.number_input(
                "سعر الكيلومتر الإضافي (جنيه) | Per-km Rate (EGP)",
                min_value=0.0,
                value=DEFAULT_PER_KM_RATE_EGP,
                step=0.5,
            )

        run_single = st.button("🚀 تشغيل الخوارزمية | Run Algorithm", use_container_width=True, type="primary")
        run_compare = st.button("📊 مقارنة الخوارزميات | Compare All 4", use_container_width=True)

    # Persist last mode in session_state so map/table don't vanish on widget interaction
    if run_compare:
        st.session_state["mode"] = "compare"
    elif run_single:
        st.session_state["mode"] = "single"

    mode = st.session_state.get("mode")

    if mode is None:
        st.info(
            "👈 اختر **موقف البداية** و**موقف الوصول** و**خوارزمية البحث** من القائمة الجانبية، ثم اضغط **تشغيل الخوارزمية** أو **مقارنة الخوارزميات**.  \n"
            "Select **Start Stop**, **Goal Stop**, and **Search Algorithm** from the sidebar, then click **Run Algorithm** or **Compare All 4**."
        )
        overview_map = create_route_map(G, stops_df, [], -1, -1, dark_mode=(get_theme() == "dark"))
        components.html(overview_map._repr_html_(), height=540)
        return

    if start_name is None or goal_name is None:
        st.warning("من فضلك اختر **موقف البداية** و**موقف الوصول** أولًا. | Please select **Start Stop** and **Goal Stop** first.")
        return

    if mode == "single" and algo_name is None:
        st.warning("من فضلك اختر **خوارزمية البحث** أولًا. | Please select a **Search Algorithm** first.")
        return

    start_node = name_to_node[start_name]
    goal_node = name_to_node[goal_name]

    if start_node == goal_node:
        st.error(
            "⚠️ لا يمكن تشغيل البحث لأن موقف البداية وموقف الوصول متطابقان. اختر موقفين مختلفين. | "
            "Start and Goal stops cannot be the same. Please select two different stops."
        )
        return

    # --- Mode 1: Single Algorithm Execution ---
    if mode == "single":
        algo_fn = ALGORITHMS[algo_name]
        path, dist_m, explored, time_ms = algo_fn(G, start_node, goal_node)
        fare_info = evaluate_trip_fare(
            dist_m, budget, base_fare=base_fare, per_km_rate=per_km_rate
        )

        st.subheader(f"نتيجة البحث باستخدام {algo_name} | Search Result ({algo_name})")
        c1, c2, c3, c4 = st.columns(4)

        if dist_m is not None:
            c1.metric(
                "المسافة الإجمالية | Total Distance",
                f"{dist_m / 1000:.2f} km",
                f"≈ {trip_minutes(dist_m):.0f} min / دقيقة",
            )
            c2.metric("العقد المستكشفة | Explored Nodes", f"{explored:,}")
            c3.metric("زمن الحساب | Algorithm Time", f"{time_ms:.2f} ms")
            c4.metric(
                "الأجرة والميزانية | Fare & Budget",
                f"{fare_info['fare']:.2f} EGP",
                f"{fare_info['status']} ({fare_info['difference']:+.2f} EGP)",
            )
            if fare_info["allowed"]:
                st.success(f"الرحلة مسموح بها ضمن ميزانيتك ({budget:.2f} جنيه). | Trip is within your budget ({budget:.2f} EGP).")
            else:
                st.error(
                    f"الرحلة غير مسموح بها: الأجرة ({fare_info['fare']:.2f} جنيه) تتجاوز الميزانية ({budget:.2f} جنيه). | "
                    f"Over budget: Fare ({fare_info['fare']:.2f} EGP) exceeds budget ({budget:.2f} EGP)."
                )
        else:
            c1.metric("المسافة الإجمالية | Total Distance", "غير متاح | N/A")
            c2.metric("العقد المستكشفة | Explored Nodes", f"{explored:,}")
            c3.metric("زمن الحساب | Algorithm Time", f"{time_ms:.2f} ms")
            c4.metric("الأجرة والميزانية | Fare & Budget", "غير متاح | N/A")
            st.error("لم يتم العثور على مسار بين الموقفين المختارين. | No path found between the selected stops.")

        route_map = create_route_map(
            G,
            stops_df,
            path,
            start_node,
            goal_node,
            distance_m=dist_m,
            fare=fare_info["fare"],
            algo_name=algo_name,
            dark_mode=(get_theme() == "dark"),
        )
        components.html(route_map._repr_html_(), height=540)

    # --- Mode 2: Compare All 4 Algorithms ---
    else:
        st.subheader(f"مقارنة الخوارزميات الأربع | Compare All 4 Algorithms: {start_name} ← {goal_name}")
        df_cmp, paths = evaluate_pair(
            G, start_node, goal_node, start_name=start_name, goal_name=goal_name
        )

        # Add fare and budget status per algorithm
        fares = []
        statuses = []
        for dist in df_cmp["distance_m"]:
            info = evaluate_trip_fare(
                dist, budget, base_fare=base_fare, per_km_rate=per_km_rate
            )
            fares.append(info["fare"])
            statuses.append(info["status"])
        df_cmp["fare_egp"] = fares
        df_cmp["budget_status"] = statuses

        df_cmp["distance_km"] = (df_cmp["distance_m"] / 1000).round(2)

        display_df = df_cmp[
            [
                "algorithm",
                "path_nodes",
                "distance_km",
                "explored",
                "time_ms",
                "fare_egp",
                "budget_status",
            ]
        ].rename(
            columns={
                "algorithm": "الخوارزمية | Algorithm",
                "path_nodes": "عقد المسار | Path Nodes",
                "distance_km": "المسافة (كم) | Distance (km)",
                "explored": "العقد المستكشفة | Explored",
                "time_ms": "زمن الحساب (ms) | Time (ms)",
                "fare_egp": "الأجرة (جنيه) | Fare (EGP)",
                "budget_status": "الميزانية | Budget Status",
            }
        )
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        insights = analyze_results(df_cmp)
        i1, i2, i3 = st.columns(3)
        i1.info(f"🏆 أقصر مسافة | Shortest: **{insights['shortest_algo'] or '—'}**")
        i2.info(f"⚡ أسرع خوارزمية | Fastest: **{insights['fastest_algo'] or '—'}**")
        if insights["heuristic_reduction_pct"] is not None:
            i3.info(
                f"🎯 تأثير Heuristic في A* | A* Heuristic: تقليل العقد بنسبة **{insights['heuristic_reduction_pct']}%** مقارنةً بـ UCS ({insights['heuristic_reduction_pct']}% fewer nodes vs UCS)"
            )

        fig = plot_comparison(df_cmp, dark_mode=(get_theme() == "dark"))
        st.pyplot(fig, use_container_width=True)

        selected_map_algo = st.selectbox(
            "عرض مسار خوارزمية على الخريطة | Show Algorithm Route on Map:", list(ALGORITHMS.keys()), index=3
        )
        row_sel = df_cmp[df_cmp["algorithm"] == selected_map_algo].iloc[0]
        route_map = create_route_map(
            G,
            stops_df,
            paths.get(selected_map_algo, []),
            start_node,
            goal_node,
            distance_m=row_sel["distance_m"],
            fare=row_sel["fare_egp"],
            algo_name=selected_map_algo,
            dark_mode=(get_theme() == "dark"),
        )
        components.html(route_map._repr_html_(), height=500)


def main():
    st.set_page_config(
        page_title="TantaFlow",
        page_icon="🚌",
        layout="wide",
    )

    G = get_graph()
    stops_df = get_stops()
    stop_names = list(stops_df["stop_name"])
    name_to_node = {
        row["stop_name"]: int(row["node_id"]) for _, row in stops_df.iterrows()
    }

    with st.sidebar:
        render_sidebar_sticker()
        theme = render_theme_toggle()
        st.divider()
        app_mode = st.radio(
            "وضع التطبيق | App Mode",
            ["🧠 وضع الخوارزميات | Algorithms Mode", "🚀 الوضع السريع | Quick Mode"],
        )
        st.divider()

    inject_theme(theme)
    render_hero(
        title="TantaFlow",
        subtitle="منصة ذكية لاختيار أسرع وأقصر مسار بين مواقف مدينة طنطا | Smart Route Planner for Tanta Bus Stops",
        badge="شبكة مواقف طنطا | Tanta Transit Network",
        theme=theme,
    )

    if app_mode.startswith("🚀"):
        simple_mode(G, stops_df, stop_names, name_to_node)
    else:
        algorithms_mode(G, stops_df, stop_names, name_to_node)


# =====================================================================
# CONSOLE TESTS  (the old __main__ blocks of each file)
# =====================================================================
def run_console_tests():
    G = load_graph()
    stops = load_stops()
    nodes = [int(n) for n in stops["node_id"]]
    names = list(stops["stop_name"])

    # 1) Each algorithm on a few stop pairs
    for algo_name, algo_fn in ALGORITHMS.items():
        print(f"\n===== {algo_name} =====")
        for i, j in [(0, 6), (1, 4), (2, 5)]:
            path, dist, explored, t = algo_fn(G, nodes[i], nodes[j])
            print(f"{names[i]} -> {names[j]}")
            if dist is not None:
                print(f"  nodes in path: {len(path)} | distance: {dist:.0f} m | "
                      f"explored: {explored} | time: {t:.1f} ms")
            else:
                print(f"  No path found | explored: {explored} | time: {t:.1f} ms")

    # 2) Fare samples
    print("\n===== Fare samples =====")
    for d in [1800, 4250, 7500]:
        res = evaluate_trip_fare(d, 15.0)
        print(f"Distance: {d} m ({d/1000:.2f} km) -> Fare: {res['fare']} EGP | "
              f"Budget: {res['budget']} EGP | Status: {res['status']} "
              f"(diff: {res['difference']:+.2f} EGP)")

    # 3) Evaluation across pairs
    results = evaluate_multiple_pairs(G, stops)
    print("\n=== Detailed Results Across Stop Pairs ===")
    print(results[["pair", "algorithm", "distance_m", "explored", "time_ms"]].to_string(index=False))

    insights = analyze_results(results)
    print("\n=== Average Performance Summary ===")
    print(insights["summary"].to_string(index=False))
    print(f"\nShortest distance algorithm : {insights['shortest_algo']}")
    print(f"Fastest algorithm           : {insights['fastest_algo']}")
    if insights["heuristic_reduction_pct"] is not None:
        print(f"A* heuristic reduction vs UCS: "
              f"{insights['heuristic_reduction_pct']}% fewer explored nodes")

    plot_comparison(results, save_path="evaluation_charts.png")
    print("\nSaved comparison chart to evaluation_charts.png")


if __name__ == "__main__":
    if "--build" in sys.argv:
        build_data()
    elif "--test" in sys.argv:
        run_console_tests()
    else:
        main()