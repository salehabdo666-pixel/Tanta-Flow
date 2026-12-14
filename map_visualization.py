"""
map_visualization.py  -  Member 4: Folium Map Visualization

Displays all Tanta bus stops on an interactive Folium map, highlights the
start and goal stops, draws the computed path over the road network, and
shows distance and fare details.
"""
import folium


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
        dist_label = f"{distance_m:.0f} م (m)" if distance_m is not None else "غير متاح | N/A"
        fare_label = f"{fare:.2f} جنيه (EGP)" if fare is not None else "غير متاح | N/A"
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
            .leaflet-container { background: #05070c !important; }
            .leaflet-popup-content-wrapper, .leaflet-popup-tip {
                background: #0d1320 !important;
                color: #f8fafc !important;
                border: 1.5px solid #1e293b !important;
                box-shadow: 0 8px 24px rgba(0, 0, 0, 0.78) !important;
            }
            .leaflet-popup-close-button { color: #94a3b8 !important; }
            .leaflet-popup-close-button:hover { color: #ffffff !important; }
            .leaflet-tooltip {
                background: #0d1320 !important;
                color: #f8fafc !important;
                border: 1px solid #3b82f6 !important;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.7) !important;
            }
            .leaflet-tooltip-top:before { border-top-color: #3b82f6 !important; }
            .leaflet-tooltip-bottom:before { border-bottom-color: #3b82f6 !important; }
            .leaflet-tooltip-left:before { border-left-color: #3b82f6 !important; }
            .leaflet-tooltip-right:before { border-right-color: #3b82f6 !important; }
            .leaflet-control-zoom a,
            .leaflet-control-layers,
            .leaflet-control-layers-expanded {
                background: #0d1320 !important;
                color: #e2e8f0 !important;
                border-color: #1e293b !important;
            }
            .leaflet-control-zoom a:hover {
                background: #152238 !important;
                color: #ffffff !important;
            }
            .leaflet-control-attribution {
                background: rgba(7, 10, 18, 0.88) !important;
                color: #94a3b8 !important;
            }
            .leaflet-control-attribution a { color: #60a5fa !important; }
        </style>
        """
        m.get_root().header.add_child(folium.Element(dark_leaflet_css))

    # Add markers for all stops
    for _, r in stops_df.dropna(subset=["lat", "lon"]).iterrows():
        node_id = int(r["node_id"])
        stop_name = r["stop_name"]
        lat, lon = float(r["lat"]), float(r["lon"])

        if start_node is not None and node_id == int(start_node):
            color = "green"
            icon_name = "play"
            role = "البداية | Start"
            badge_bg = "#064e3b" if dark_mode else "#dcfce7"
            badge_fg = "#6ee7b7" if dark_mode else "#15803d"
        elif goal_node is not None and node_id == int(goal_node):
            color = "red"
            icon_name = "flag-checkered"
            role = "الوصول | Goal"
            badge_bg = "#7f1d1d" if dark_mode else "#fee2e2"
            badge_fg = "#fca5a5" if dark_mode else "#b91c1c"
        else:
            color = "lightblue"
            icon_name = "bus"
            role = "موقف | Stop"
            badge_bg = "#152238" if dark_mode else "#eff6ff"
            badge_fg = "#60a5fa" if dark_mode else "#2563eb"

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

    # Add floating summary card when route details are available
    if distance_m is not None:
        fare_str = f"{fare:.2f} جنيه (EGP)" if fare is not None else "—"
        algo_str = algo_name or "المسار | Route"
        card_bg = "rgba(9, 13, 22, 0.94)" if dark_mode else "rgba(255, 255, 255, 0.96)"
        card_border = "#2563eb" if dark_mode else "#bfdbfe"
        card_text = "#e2e8f0" if dark_mode else "#0f172a"
        card_title = "#f8fafc" if dark_mode else "#1e3a8a"
        card_label = "#60a5fa" if dark_mode else "#1d4ed8"
        card_div = "#1e293b" if dark_mode else "#eff6ff"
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
            <div style="margin-bottom: 4px;"><b style="color:{card_label};">المسافة | Distance:</b> {distance_m:,.0f} m ({distance_m/1000:.2f} km)</div>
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
