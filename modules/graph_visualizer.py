"""
graph_visualizer.py
===================
Purpose: Visualize the transaction graph using NetworkX and Matplotlib.

NetworkX builds the graph object (nodes + directed edges).
Matplotlib renders it as a figure that Streamlit can display with st.pyplot().

The visualization uses:
  - Circular layout for clean, readable positioning
  - Color coding: normal nodes (blue), cycle nodes (red), long-chain start (orange)
  - Arrow-tipped edges to show transaction direction
  - Labels to identify each account
"""

import networkx as nx
import matplotlib
matplotlib.use("Agg")          # Use non-interactive backend (required for Streamlit)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


def draw_graph(
    graph: dict,
    highlight_cycles: list = None,
    highlight_chains: list = None,
) -> plt.Figure:
    """
    Draw the transaction graph and return a Matplotlib Figure.

    Parameters
    ----------
    graph             : dict  — Adjacency list of the transaction graph
    highlight_cycles  : list  — List of cycle paths (each path is a list of accounts)
    highlight_chains  : list  — List of long chain paths (each is a list of accounts)

    Returns
    -------
    matplotlib.figure.Figure — The rendered graph figure for Streamlit display
    """

    # ── Build the NetworkX directed graph ──────────────────────────────────────
    # DiGraph = Directed Graph (edges have direction, like transactions)
    G = nx.DiGraph()

    # Add all nodes (accounts) and directed edges (transactions)
    for sender, receivers in graph.items():
        G.add_node(sender)
        for receiver in receivers:
            G.add_edge(sender, receiver)

    # ── Determine node colors ──────────────────────────────────────────────────
    # Default colour for all nodes
    node_color_map = {node: "#4A90E2" for node in G.nodes()}   # Blue = normal

    # Colour nodes that are part of a detected cycle in RED
    if highlight_cycles:
        for cycle_path in highlight_cycles:
            for account in cycle_path:
                if account in node_color_map:
                    node_color_map[account] = "#E74C3C"  # Red = cycle

    # Colour nodes in long chains ORANGE (but don't override cycle red)
    if highlight_chains:
        for chain_path in highlight_chains:
            for account in chain_path:
                if account in node_color_map and node_color_map[account] == "#4A90E2":
                    node_color_map[account] = "#F39C12"  # Orange = long chain

    # Build the final color list (must match G.nodes() order)
    node_colors = [node_color_map[node] for node in G.nodes()]

    # ── Choose layout ──────────────────────────────────────────────────────────
    # spring_layout distributes nodes nicely using a force-directed algorithm
    # 'seed' ensures the layout is the same every run (reproducible)
    if len(G.nodes()) > 0:
        pos = nx.spring_layout(G, seed=42, k=2.5)
    else:
        pos = {}

    # ── Draw the graph ─────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(12, 8))
    fig.patch.set_facecolor("#0E1117")   # Dark background to match Streamlit dark mode
    ax.set_facecolor("#0E1117")

    # Draw edges (transaction arrows)
    nx.draw_networkx_edges(
        G, pos,
        ax            = ax,
        edge_color    = "#7F8C8D",       # Grey arrows
        arrows        = True,
        arrowsize     = 20,
        arrowstyle    = "-|>",
        width         = 1.8,
        connectionstyle = "arc3,rad=0.1",  # Slight curve to see bidirectional edges
    )

    # Draw nodes (account circles)
    nx.draw_networkx_nodes(
        G, pos,
        ax          = ax,
        node_color  = node_colors,
        node_size   = 1200,
        alpha       = 0.95,
    )

    # Draw account name labels
    nx.draw_networkx_labels(
        G, pos,
        ax         = ax,
        font_size  = 10,
        font_color = "white",
        font_weight = "bold",
    )

    # ── Legend ─────────────────────────────────────────────────────────────────
    legend_patches = [
        mpatches.Patch(color="#4A90E2", label="Normal Account"),
        mpatches.Patch(color="#E74C3C", label="Cycle Detected"),
        mpatches.Patch(color="#F39C12", label="Long Chain"),
    ]
    ax.legend(
        handles    = legend_patches,
        loc        = "upper left",
        facecolor  = "#1E2329",
        edgecolor  = "#7F8C8D",
        labelcolor = "white",
        fontsize   = 9,
    )

    ax.set_title(
        "Transaction Graph — Account Network",
        color     = "white",
        fontsize  = 14,
        fontweight= "bold",
        pad       = 15,
    )
    ax.axis("off")
    plt.tight_layout()

    return fig
