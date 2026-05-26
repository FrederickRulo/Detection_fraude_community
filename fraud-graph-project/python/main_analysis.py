"""
main_analysis.py — Analyse principale du graphe social frauduleux
Projet : Détection de fraude et analyse de communautés
"""

import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from collections import defaultdict
import warnings
warnings.filterwarnings("ignore")

# ─── Construction du graphe social ────────────────────────────────────────────

def build_social_graph() -> nx.Graph:
    """Construit le graphe social avec pondération (confiance)."""
    G = nx.Graph()

    # Individus avec attributs
    individuals = {
        "U1":  {"community": "dealer",    "suspect": True,  "trust": 0.2},
        "U2":  {"community": "dealer",    "suspect": True,  "trust": 0.25},
        "U3":  {"community": "dealer",    "suspect": True,  "trust": 0.22},
        "U4":  {"community": "consumer",  "suspect": False, "trust": 0.5},
        "U5":  {"community": "normal",    "suspect": False, "trust": 0.75},
        "U6":  {"community": "supplier",  "suspect": True,  "trust": 0.1},
        "U7":  {"community": "consumer",  "suspect": False, "trust": 0.45},
        "U8":  {"community": "normal",    "suspect": False, "trust": 0.8},
        "U9":  {"community": "normal",    "suspect": False, "trust": 0.82},
        "U10": {"community": "normal",    "suspect": False, "trust": 0.78},
    }
    G.add_nodes_from((n, attr) for n, attr in individuals.items())

    # Relations (poids = fréquence d'interaction / confiance)
    edges = [
        ("U1", "U2", 0.90),
        ("U2", "U3", 0.85),
        ("U1", "U3", 0.88),  # triangle suspect
        ("U1", "U4", 0.50),
        ("U1", "U7", 0.45),
        ("U6", "U1", 0.30),
        ("U6", "U2", 0.30),
        ("U4", "U5", 0.70),
        ("U5", "U8", 0.75),
        ("U8", "U9", 0.80),
        ("U9", "U10", 0.82),
        ("U7", "U10", 0.60),
    ]
    for u, v, w in edges:
        G.add_edge(u, v, weight=w)

    return G


# ─── Métriques ─────────────────────────────────────────────────────────────────

def compute_metrics(G: nx.Graph) -> dict:
    """Calcule les métriques de centralité et de structure."""
    metrics = {}

    metrics["degree_centrality"]       = nx.degree_centrality(G)
    metrics["betweenness_centrality"]  = nx.betweenness_centrality(G, weight="weight")
    metrics["closeness_centrality"]    = nx.closeness_centrality(G)
    metrics["eigenvector_centrality"]  = nx.eigenvector_centrality(G, weight="weight", max_iter=500)
    metrics["clustering_coefficient"]  = nx.clustering(G, weight="weight")
    metrics["density"]                 = nx.density(G)
    metrics["is_connected"]            = nx.is_connected(G)
    metrics["num_components"]          = nx.number_connected_components(G)
    metrics["avg_clustering"]          = nx.average_clustering(G, weight="weight")

    # Trust score agrégé (moyenne pondérée des voisins)
    trust_scores = {}
    for node in G.nodes():
        neighbors = list(G.neighbors(node))
        if neighbors:
            weights = [G[node][n].get("weight", 0.5) for n in neighbors]
            trust_scores[node] = np.mean(weights)
        else:
            trust_scores[node] = 0.5
    metrics["trust_scores"] = trust_scores

    return metrics


# ─── Détection de communautés ──────────────────────────────────────────────────

def detect_communities(G: nx.Graph) -> dict:
    """Détecte les communautés avec l'algorithme de Louvain (greedy modularity)."""
    from networkx.algorithms.community import greedy_modularity_communities
    communities = list(greedy_modularity_communities(G))
    community_map = {}
    for idx, comm in enumerate(communities):
        for node in comm:
            community_map[node] = idx
    return community_map, communities


def find_cliques(G: nx.Graph):
    """Trouve toutes les cliques maximales (motifs suspects)."""
    cliques = list(nx.find_cliques(G))
    cliques.sort(key=len, reverse=True)
    return cliques


# ─── Mesure de confiance ───────────────────────────────────────────────────────

def trust_between(G: nx.Graph, u: str, v: str) -> float:
    """
    Mesure la confiance entre deux individus via le plus court chemin pondéré.
    Plus le chemin est court et les poids élevés, plus la confiance est haute.
    """
    try:
        # Convertir poids en "coût" inversé (1 - weight)
        H = G.copy()
        for a, b, d in H.edges(data=True):
            H[a][b]["cost"] = 1.0 - d.get("weight", 0.5)

        path_length = nx.shortest_path_length(H, u, v, weight="cost")
        trust = max(0.0, 1.0 - path_length)
        return round(trust, 3)
    except nx.NetworkXNoPath:
        return 0.0


# ─── Rapport de fraude ─────────────────────────────────────────────────────────

def generate_fraud_report(G: nx.Graph, metrics: dict, cliques: list):
    """Génère un rapport textuel de détection de fraude."""
    print("\n" + "="*60)
    print("  RAPPORT DE DÉTECTION DE FRAUDE")
    print("="*60)

    print(f"\n📊 Structure du graphe :")
    print(f"   Sommets   : {G.number_of_nodes()}")
    print(f"   Arêtes    : {G.number_of_edges()}")
    print(f"   Densité   : {metrics['density']:.4f}")
    print(f"   Connexe   : {'Oui' if metrics['is_connected'] else 'Non'}")
    print(f"   Clustering : {metrics['avg_clustering']:.4f}")

    print(f"\n🎯 Top 3 noeuds les plus centraux (betweenness) :")
    bc = sorted(metrics["betweenness_centrality"].items(), key=lambda x: -x[1])
    for node, score in bc[:3]:
        status = "⚠ SUSPECT" if G.nodes[node].get("suspect") else ""
        print(f"   {node}: {score:.4f}  {status}")

    print(f"\n🔴 Cliques maximales (motifs fermés suspects) :")
    for i, clique in enumerate(cliques[:5]):
        suspects_in_clique = [n for n in clique if G.nodes[n].get("suspect")]
        flag = " ← ALERTE" if len(suspects_in_clique) >= 2 else ""
        print(f"   Clique {i+1} ({len(clique)} membres) : {clique}{flag}")

    print(f"\n🔐 Mesures de confiance (paires clés) :")
    pairs = [("U1","U4"), ("U6","U4"), ("U8","U5"), ("U1","U10")]
    for u, v in pairs:
        t = trust_between(G, u, v)
        print(f"   Confiance({u}↔{v}) = {t}")

    print("\n" + "="*60)


# ─── Visualisation ─────────────────────────────────────────────────────────────

def visualize(G: nx.Graph, metrics: dict, community_map: dict, output_path="graph_visualization.png"):
    """Génère une visualisation du graphe social."""

    COMMUNITY_COLORS = {
        "dealer":   "#e74c3c",
        "supplier": "#e67e22",
        "consumer": "#3498db",
        "normal":   "#2ecc71",
    }

    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    fig.patch.set_facecolor("#0d1117")

    pos = nx.spring_layout(G, seed=42, k=2.5)

    # — Graphe 1 : par type de communauté déclarée ——
    ax1 = axes[0]
    ax1.set_facecolor("#0d1117")
    ax1.set_title("Communautés (types déclarés)", color="white", fontsize=13, pad=15)

    node_colors = [COMMUNITY_COLORS.get(G.nodes[n].get("community", "normal"), "#aaa") for n in G.nodes()]
    node_sizes  = [600 + metrics["betweenness_centrality"][n] * 3000 for n in G.nodes()]
    edge_widths = [G[u][v].get("weight", 0.5) * 3 for u, v in G.edges()]
    edge_colors = ["#e74c3c" if G[u][v].get("weight", 0.5) > 0.8 else "#555" for u, v in G.edges()]

    nx.draw_networkx_edges(G, pos, ax=ax1, width=edge_widths, edge_color=edge_colors, alpha=0.7)
    nx.draw_networkx_nodes(G, pos, ax=ax1, node_color=node_colors, node_size=node_sizes, alpha=0.9)
    nx.draw_networkx_labels(G, pos, ax=ax1, font_color="white", font_size=9, font_weight="bold")

    legend_patches = [mpatches.Patch(color=c, label=k) for k, c in COMMUNITY_COLORS.items()]
    ax1.legend(handles=legend_patches, loc="lower left", facecolor="#1a1a2e", labelcolor="white")

    # — Graphe 2 : par communauté détectée algorithmiquement ——
    ax2 = axes[1]
    ax2.set_facecolor("#0d1117")
    ax2.set_title("Communautés détectées (Louvain)", color="white", fontsize=13, pad=15)

    palette = ["#9b59b6", "#1abc9c", "#f39c12", "#e74c3c", "#3498db"]
    comm_colors = [palette[community_map.get(n, 0) % len(palette)] for n in G.nodes()]

    nx.draw_networkx_edges(G, pos, ax=ax2, width=edge_widths, edge_color="#444", alpha=0.6)
    nx.draw_networkx_nodes(G, pos, ax=ax2, node_color=comm_colors, node_size=node_sizes, alpha=0.9)
    nx.draw_networkx_labels(G, pos, ax=ax2, font_color="white", font_size=9, font_weight="bold")

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="#0d1117")
    print(f"\n📈 Visualisation sauvegardée : {output_path}")
    plt.close()


# ─── Point d'entrée ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("🕸️  Fraud Graph Analysis — Démarrage\n")

    G = build_social_graph()
    metrics = compute_metrics(G)
    community_map, communities = detect_communities(G)
    cliques = find_cliques(G)

    generate_fraud_report(G, metrics, cliques)
    visualize(G, metrics, community_map, "graph_visualization.png")

    print("\n✅ Analyse complète terminée.")
