"""
data_loader.py  -  Member 1: Data Collection & Graph Construction
Run:  pip install osmnx geopy folium pandas
      python data_loader.py
Outputs: stops.csv, stops_map.html, graph.graphml, stops_snapped.csv
"""
import pandas as pd
import networkx as nx
import osmnx as ox
import folium

# ---------- 1) Data Collection ----------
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
        ("شوارع (Esri Streets)", "World_Street_Map", True),
        ("أقمار صناعية (Satellite)", "World_Imagery", False),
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

# ---------- 2) Road Network ----------
def build_graph(df, path="graph.graphml"):
    # Nodes = intersections, Edges = road segments, weight = 'length' (meters)
    center = (df["lat"].mean(), df["lon"].mean())
    G = ox.graph_from_point(center, dist=9000, network_type="drive")
    ox.save_graphml(G, path)
    return G


# ---------- 3) Snapping ----------
def snap_stops(G, df, path="stops_snapped.csv"):
    df = df.dropna(subset=["lat", "lon"]).copy()
    nodes, dists = ox.distance.nearest_nodes(
        G, X=df["lon"], Y=df["lat"], return_dist=True
    )
    df["node_id"] = nodes
    df["snap_dist_m"] = dists.round(1)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return df


# ---------- Helpers for the team (AI search formulation) ----------
def load_graph(path="graph.graphml"):
    return ox.load_graphml(path)


def load_stops(path="stops_snapped.csv"):
    return pd.read_csv(path)


def get_neighbors(G, node):
    """Actions / Transition model: [(next_node, cost_in_meters), ...]"""
    result = []
    for nxt in G.successors(node):
        cost = min(d.get("length", 0) for d in G[node][nxt].values())
        result.append((nxt, cost))
    return result


if __name__ == "__main__":
    stops = collect_stops()
    verify_on_map(stops)          # open stops_map.html and check the pins
    G = build_graph(stops)
    snapped = snap_stops(G, stops)
    print(f"Nodes: {G.number_of_nodes()} | Edges: {G.number_of_edges()}")
    print(snapped[["stop_name", "node_id", "snap_dist_m"]])