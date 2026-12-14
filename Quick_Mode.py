"""
quick_mode.py  -  Quick Mode (simple UI, runs our own A* search behind the scenes)

Task: trip planner for everyday riders. The UI shows no algorithm details, but the
route is computed by our own A* implementation (Haversine heuristic).

The user picks start stop, goal stop and budget, and gets:
  - distance (km)
  - estimated trip time (minutes)
  - fare (EGP) and budget check
  - route drawn on a Folium map

Public function used by main.py:
    simple_mode(G, stops_df, stop_names, name_to_node)

Run it alone:   streamlit run quick_mode.py
Needs in the same folder: ui_theme.py, graph.graphml, stops_snapped.csv
Requirements:   pip install streamlit osmnx folium pandas networkx
"""
import heapq
import math
import os
import time

import folium
import networkx as nx
import osmnx as ox
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from ui_theme import get_theme, inject_theme, render_hero, render_sidebar_sticker, render_theme_toggle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GRAPH_PATH = os.path.join(BASE_DIR, "graph.graphml")
STOPS_PATH = os.path.join(BASE_DIR, "stops_snapped.csv")

DEFAULT_BASE_FARE_EGP = 5.0
DEFAULT_PER_KM_RATE_EGP = 2.5
AVG_SPEED_KMH = 25          # assumed average city speed for the time estimate


# ---------------------------------------------------------------------
# Our own A* search (same code as in the algorithms module)
# ---------------------------------------------------------------------
def get_neighbors(G, node):
    """Actions / Transition model: [(next_node, cost_in_meters), ...]"""
    result = []
    for nxt in G.successors(node):
        cost = min(d.get("length", 0) for d in G[node][nxt].values())
        result.append((nxt, cost))
    return result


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


def check_budget(fare, budget):
    """Returns dict: allowed, status, difference (budget - fare)."""
    diff = round(float(budget) - fare, 2)
    allowed = fare <= float(budget)
    return {"allowed": allowed, "status": "مسموح" if allowed else "غير مسموح", "difference": diff}


def trip_minutes(meters, speed_kmh=AVG_SPEED_KMH):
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
# UI (called from main.py, or from run_standalone below)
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
    info = check_budget(fare, budget)

    st.subheader(f"{start_name} ← {goal_name}")
    c1, c2, c3 = st.columns(3)
    c1.metric("المسافة | Distance", f"{meters / 1000:.2f} km / كم")
    c2.metric("الزمن المتوقع | Est. Time", f"≈ {trip_minutes(meters):.0f} min / دقيقة")
    c3.metric("الأجرة | Fare", f"{fare:.2f} EGP", f"{info['status']} ({info['difference']:+.2f} EGP)")

    if info["allowed"]:
        st.success(f"الرحلة مسموح بها ضمن ميزانيتك ({budget:.2f} جنيه). | Trip is within your budget ({budget:.2f} EGP).")
    else:
        st.error(f"الأجرة ({fare:.2f} جنيه) تتجاوز الميزانية ({budget:.2f} جنيه). | Fare ({fare:.2f} EGP) exceeds budget ({budget:.2f} EGP).")

    components.html(create_quick_map(G, stops_df, path, start_node, goal_node, dark_mode=(get_theme() == "dark"))._repr_html_(), height=540)


# ---------------------------------------------------------------------
# Standalone run:  streamlit run quick_mode.py
# ---------------------------------------------------------------------
@st.cache_resource(show_spinner="جاري تحميل شبكة طرق طنطا...")
def _load_graph():
    return ox.load_graphml(GRAPH_PATH)


@st.cache_data
def _load_stops():
    return pd.read_csv(STOPS_PATH)


def run_standalone():
    st.set_page_config(page_title="TantaFlow - Quick Mode", page_icon="🚌", layout="wide")
    with st.sidebar:
        theme = render_theme_toggle()
        st.divider()
    inject_theme(theme)
    render_hero(
        title="TantaFlow - الوضع السريع | Quick Mode",
        subtitle="خطّط رحلتك بين مواقف طنطا واعرف المسافة والزمن والأجرة بسهولة | Instant Tanta Trip Planner",
        badge="الوضع السريع | Quick Mode",
        theme=theme,
    )
    G = _load_graph()
    stops_df = _load_stops()
    stop_names = list(stops_df["stop_name"])
    name_to_node = {r["stop_name"]: int(r["node_id"]) for _, r in stops_df.iterrows()}
    simple_mode(G, stops_df, stop_names, name_to_node)


if __name__ == "__main__":
    run_standalone()