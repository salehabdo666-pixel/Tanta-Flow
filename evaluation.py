"""
evaluation.py  -  Member 4: AI Performance Evaluation

Compares BFS, DFS, UCS, and A* across one or more stop pairs on:
- Path distance (meters)
- Number of explored nodes
- Execution time (milliseconds)
- Heuristic impact (A* vs UCS explored nodes reduction)
Also generates comparison charts using Matplotlib.
"""
import matplotlib.pyplot as plt
import pandas as pd

from BFS import bfs
from DFS import dfs
from astar import astar
from ucs import ucs

ALGORITHMS = {
    "BFS": bfs,
    "DFS": dfs,
    "UCS": ucs,
    "A*": astar,
}


def evaluate_pair(G, start_node, goal_node, start_name="", goal_name=""):
    """
    Run all 4 search algorithms on a single (start_node, goal_node) pair.

    Returns (results_df, paths_by_algo).
    """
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
    """
    Run all 4 algorithms across multiple stop index pairs.

    If pairs is None, evaluates a default set of representative pairs.
    """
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
    """
    Compute high-level insights from an evaluation DataFrame.

    Returns a dict with shortest_algo, fastest_algo, heuristic_reduction_pct,
    and per-algorithm averages.
    """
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
    shortest_algos = summary.loc[
        summary["avg_distance_m"] == min_dist, "algorithm"
    ].tolist()
    shortest_algo = " & ".join(shortest_algos)

    min_time = summary["avg_time_ms"].min()
    fastest_algos = summary.loc[
        summary["avg_time_ms"] == min_time, "algorithm"
    ].tolist()
    fastest_algo = " & ".join(fastest_algos)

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
    """
    Create a 3-panel Matplotlib figure comparing Distance, Explored Nodes,
    and Execution Time across the 4 algorithms.
    """
    analysis = analyze_results(df)
    summary = analysis["summary"]

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
    colors = ["#3b82f6", "#f59e0b", "#10b981", "#8b5cf6"]

    if dark_mode:
        fig.patch.set_facecolor("#0d1320")

    metrics = [
        ("avg_distance_m", "Total Distance (m)", "Distance Comparison"),
        ("avg_explored", "Explored Nodes", "Nodes Explored"),
        ("avg_time_ms", "Execution Time (ms)", "Execution Time"),
    ]

    for ax, (col, ylabel, title) in zip(axes, metrics):
        if dark_mode:
            ax.set_facecolor("#090d16")
            ax.tick_params(colors="#cbd5e1")
            for spine in ax.spines.values():
                spine.set_color("#1e293b")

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


if __name__ == "__main__":
    from data_loader import load_graph, load_stops

    G = load_graph()
    stops = load_stops()

    results = evaluate_multiple_pairs(G, stops)
    print("=== Detailed Results Across Stop Pairs ===")
    print(results[["pair", "algorithm", "distance_m", "explored", "time_ms"]].to_string(index=False))

    insights = analyze_results(results)
    print("\n=== Average Performance Summary ===")
    print(insights["summary"].to_string(index=False))
    print(f"\nShortest distance algorithm : {insights['shortest_algo']}")
    print(f"Fastest algorithm           : {insights['fastest_algo']}")
    if insights["heuristic_reduction_pct"] is not None:
        print(
            f"A* heuristic reduction vs UCS: "
            f"{insights['heuristic_reduction_pct']}% fewer explored nodes"
        )

    plot_comparison(results, save_path="evaluation_charts.png")
    print("\nSaved comparison chart to evaluation_charts.png")
