"""
app.py  -  Member 4: Streamlit User Interface

Allows the user to:
- Select start and goal stops in Tanta
- Choose a search algorithm (BFS, DFS, UCS, A*)
- Enter available budget (EGP)
- Run the selected algorithm and inspect distance, explored nodes, time, fare, and map
- Compare all 4 algorithms side-by-side with a table and charts
"""
import os
import streamlit as st
import streamlit.components.v1 as components

from data_loader import load_graph, load_stops
from evaluation import ALGORITHMS, analyze_results, evaluate_pair, plot_comparison
from fare import DEFAULT_BASE_FARE_EGP, DEFAULT_PER_KM_RATE_EGP, evaluate_trip_fare
from map_visualization import create_route_map
from ui_theme import inject_theme, render_hero, render_sidebar_sticker, render_theme_toggle

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


@st.cache_resource(show_spinner="جاري تحميل شبكة طرق طنطا...")
def get_graph():
    return load_graph(os.path.join(BASE_DIR, "graph.graphml"))


@st.cache_data
def get_stops():
    return load_stops(os.path.join(BASE_DIR, "stops_snapped.csv"))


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

    # --- Sidebar Controls ---
    with st.sidebar:
        render_sidebar_sticker()
        theme = render_theme_toggle()
        st.divider()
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

    inject_theme(theme)
    render_hero(
        title="TantaFlow",
        subtitle="تطبيق خوارزميات الذكاء الاصطناعي (BFS, DFS, UCS, A*) على شبكة طرق طنطا | AI Route Finder on Tanta Road Network",
        badge="شبكة مواقف طنطا | Tanta Transit Network",
        theme=theme,
    )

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
        overview_map = create_route_map(G, stops_df, [], -1, -1, dark_mode=(theme == "dark"))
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
            c1.metric("المسافة الإجمالية | Total Distance", f"{dist_m:,.0f} m", f"{dist_m / 1000:.2f} km / كم")
            c2.metric("العقد المستكشفة | Explored Nodes", f"{explored:,}")
            c3.metric("وقت التنفيذ | Execution Time", f"{time_ms:.2f} ms")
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
            c3.metric("وقت التنفيذ | Execution Time", f"{time_ms:.2f} ms")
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
            dark_mode=(theme == "dark"),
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

        display_df = df_cmp[
            [
                "algorithm",
                "path_nodes",
                "distance_m",
                "explored",
                "time_ms",
                "fare_egp",
                "budget_status",
            ]
        ].rename(
            columns={
                "algorithm": "الخوارزمية | Algorithm",
                "path_nodes": "عقد المسار | Path Nodes",
                "distance_m": "المسافة (م) | Distance (m)",
                "explored": "العقد المستكشفة | Explored",
                "time_ms": "الوقت (ms) | Time (ms)",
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

        fig = plot_comparison(df_cmp, dark_mode=(theme == "dark"))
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
            dark_mode=(theme == "dark"),
        )
        components.html(route_map._repr_html_(), height=500)


if __name__ == "__main__":
    main()
