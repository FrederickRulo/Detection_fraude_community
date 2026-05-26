"""
visualization.py — Visualisation du graphe social et des résultats d'analyse
"""

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np


PALETTE = {
    "dealer":   "#e74c3c",
    "supplier": "#e67e22",
    "consumer": "#3498db",
    "normal":   "#2ecc71",
    "unknown":  "#95a5a6",
}

BG = "#0d1117"
FG = "white"


def _base_layout(G: nx.Graph):
    return nx.spring_layout(G, seed=42, k=2.5)


def plot_communities(G: nx.Graph,
                     community_map: dict,
                     output: str = "communities.png") -> None:
    """Vue côte à côte : types déclarés vs communautés Louvain."""
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    fig.patch.set_facecolor(BG)
    pos = _base_layout(G)

    bc = nx.betweenness_centrality(G, weight="weight")
    node_sizes  = [500 + bc[n] * 3000 for n in G.nodes()]
    edge_widths = [G[u][v].get("weight", 0.5) * 3 for u, v in G.edges()]

    # — Graphe 1 : types déclarés —
    ax1 = axes[0]
    ax1.set_facecolor(BG)
    ax1.set_title("Types déclarés", color=FG, fontsize=13)
    colors1 = [PALETTE.get(G.nodes[n].get("community", "unknown"), "#aaa")
               for n in G.nodes()]
    edge_c = ["#e74c3c" if G[u][v].get("weight",0) > 0.8 else "#555"
              for u, v in G.edges()]
    nx.draw_networkx_edges(G, pos, ax=ax1, width=edge_widths,
                           edge_color=edge_c, alpha=0.7)
    nx.draw_networkx_nodes(G, pos, ax=ax1, node_color=colors1,
                           node_size=node_sizes, alpha=0.9)
    nx.draw_networkx_labels(G, pos, ax=ax1, font_color=FG,
                            font_size=9, font_weight="bold")
    patches = [mpatches.Patch(color=c, label=k) for k, c in PALETTE.items()
               if k != "unknown"]
    ax1.legend(handles=patches, loc="lower left",
               facecolor="#1a1a2e", labelcolor=FG)

    # — Graphe 2 : Louvain —
    ax2 = axes[1]
    ax2.set_facecolor(BG)
    ax2.set_title("Communautés Louvain", color=FG, fontsize=13)
    louvain_colors = ["#9b59b6","#1abc9c","#f39c12","#e74c3c","#3498db"]
    colors2 = [louvain_colors[community_map.get(n, 0) % len(louvain_colors)]
               for n in G.nodes()]
    nx.draw_networkx_edges(G, pos, ax=ax2, width=edge_widths,
                           edge_color="#444", alpha=0.6)
    nx.draw_networkx_nodes(G, pos, ax=ax2, node_color=colors2,
                           node_size=node_sizes, alpha=0.9)
    nx.draw_networkx_labels(G, pos, ax=ax2, font_color=FG,
                            font_size=9, font_weight="bold")

    plt.tight_layout()
    plt.savefig(output, dpi=150, bbox_inches="tight", facecolor=BG)
    print(f"  Sauvegardé : {output}")
    plt.close()


def plot_metrics(G: nx.Graph, output: str = "metrics.png") -> None:
    """Barres des métriques de centralité pour chaque individu."""
    nodes = sorted(G.nodes())
    bc = nx.betweenness_centrality(G, weight="weight")
    dc = nx.degree_centrality(G)
    pr = nx.pagerank(G, weight="weight")

    x = np.arange(len(nodes))
    width = 0.25

    fig, ax = plt.subplots(figsize=(14, 6))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    ax.bar(x - width, [bc[n] for n in nodes], width,
           label="Betweenness", color="#e74c3c", alpha=0.85)
    ax.bar(x,         [dc[n] for n in nodes], width,
           label="Degree",      color="#3498db", alpha=0.85)
    ax.bar(x + width, [pr[n] for n in nodes], width,
           label="PageRank",    color="#2ecc71", alpha=0.85)

    ax.set_xticks(x)
    ax.set_xticklabels(nodes, color=FG)
    ax.tick_params(colors=FG)
    ax.set_ylabel("Score", color=FG)
    ax.set_title("Métriques de centralité", color=FG, fontsize=13)
    ax.legend(facecolor="#1a1a2e", labelcolor=FG)
    ax.spines[:].set_color("#333")

    plt.tight_layout()
    plt.savefig(output, dpi=150, bbox_inches="tight", facecolor=BG)
    print(f"  Sauvegardé : {output}")
    plt.close()


def plot_trust_heatmap(G: nx.Graph, output: str = "trust_heatmap.png") -> None:
    """Heatmap de la confiance entre toutes les paires d'individus."""
    nodes = sorted(G.nodes())
    n = len(nodes)
    idx = {v: i for i, v in enumerate(nodes)}
    matrix = np.zeros((n, n))

    for u in nodes:
        for v in nodes:
            if u == v:
                matrix[idx[u]][idx[v]] = 1.0
            elif G.has_edge(u, v):
                matrix[idx[u]][idx[v]] = G[u][v].get("weight", 0.5)
            else:
                try:
                    H = G.copy()
                    for a, b, d in H.edges(data=True):
                        H[a][b]["cost"] = 1.0 - d.get("weight", 0.5)
                    d_val = nx.shortest_path_length(H, u, v, weight="cost")
                    matrix[idx[u]][idx[v]] = max(0.0, 1.0 - d_val)
                except nx.NetworkXNoPath:
                    matrix[idx[u]][idx[v]] = 0.0

    fig, ax = plt.subplots(figsize=(10, 8))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    im = ax.imshow(matrix, cmap="RdYlGn", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels(nodes, rotation=45, color=FG)
    ax.set_yticklabels(nodes, color=FG)
    ax.set_title("Heatmap de confiance entre individus", color=FG, fontsize=13)
    plt.colorbar(im, ax=ax, label="Confiance")

    for i in range(n):
        for j in range(n):
            ax.text(j, i, f"{matrix[i][j]:.2f}", ha="center", va="center",
                    fontsize=7, color="black" if matrix[i][j] > 0.5 else "white")

    plt.tight_layout()
    plt.savefig(output, dpi=150, bbox_inches="tight", facecolor=BG)
    print(f"  Sauvegardé : {output}")
    plt.close()


if __name__ == "__main__":
    from main_analysis import build_social_graph, detect_communities
    G = build_social_graph()
    cmap, _ = detect_communities(G)
    print("Génération des visualisations...")
    plot_communities(G, cmap, "communities.png")
    plot_metrics(G, "metrics.png")
    plot_trust_heatmap(G, "trust_heatmap.png")
    print("✅ Terminé.")
