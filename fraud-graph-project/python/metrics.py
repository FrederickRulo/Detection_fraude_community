"""
metrics.py — Calcul des métriques de centralité et de structure du graphe
Projet : Détection de fraude et analyse de communautés
"""

import networkx as nx
import numpy as np
from typing import Dict, Tuple


def degree_centrality(G: nx.Graph) -> Dict[str, float]:
    """
    Centralité de degré : fraction des voisins connectés.
    C_D(v) = deg(v) / (|V| - 1)
    """
    return nx.degree_centrality(G)


def betweenness_centrality(G: nx.Graph) -> Dict[str, float]:
    """
    Centralité d'intermédiarité : proportion de plus courts chemins passant par v.
    C_B(v) = Σ σ_st(v) / σ_st  pour s≠v≠t
    Un score élevé = nœud pont entre communautés → coordinateur suspect.
    """
    return nx.betweenness_centrality(G, weight="weight", normalized=True)


def closeness_centrality(G: nx.Graph) -> Dict[str, float]:
    """
    Centralité de proximité : inverse de la somme des distances.
    C_C(v) = (|V|-1) / Σ d(u,v)
    Un score élevé = individu proche de tout le monde → diffuseur d'information.
    """
    return nx.closeness_centrality(G)


def eigenvector_centrality(G: nx.Graph) -> Dict[str, float]:
    """
    Centralité propre : influence des voisins.
    Similaire à PageRank — être connecté à des gens importants compte davantage.
    """
    try:
        return nx.eigenvector_centrality(G, weight="weight", max_iter=500)
    except nx.PowerIterationFailedConvergence:
        return {n: 0.0 for n in G.nodes()}


def pagerank(G: nx.Graph, damping: float = 0.85) -> Dict[str, float]:
    """
    PageRank : mesure l'influence dans le réseau.
    PR(v) = (1-d)/|V| + d * Σ PR(u)/deg(u)  pour u ∈ N(v)
    """
    return nx.pagerank(G, alpha=damping, weight="weight", max_iter=200)


def clustering_coefficients(G: nx.Graph) -> Dict[str, float]:
    """
    Coefficient de clustering local : fraction des triplets fermés autour de v.
    Un coefficient élevé dans un groupe de suspects = clique fermée → alerte.
    """
    return nx.clustering(G, weight="weight")


def graph_density(G: nx.Graph) -> float:
    """
    Densité globale du graphe : δ(G) = 2|E| / (|V|*(|V|-1))
    0 = graphe vide, 1 = graphe complet (Kn)
    """
    return nx.density(G)


def trust_score(G: nx.Graph, node: str) -> float:
    """
    Score de confiance agrégé d'un individu :
    moyenne pondérée des poids de ses arêtes × son clustering.
    """
    neighbors = list(G.neighbors(node))
    if not neighbors:
        return 0.5

    avg_weight = np.mean([G[node][n].get("weight", 0.5) for n in neighbors])
    cc = nx.clustering(G, node, weight="weight")
    # Pénalité si suspect
    penalty = 0.3 if G.nodes[node].get("suspect", False) else 0.0

    return float(np.clip(avg_weight * (1 + cc) / 2 - penalty, 0.0, 1.0))


def fraud_risk_score(G: nx.Graph, node: str,
                     bc: Dict[str, float],
                     cc: Dict[str, float]) -> float:
    """
    Score de risque de fraude pour un individu (0 = sûr, 1 = très suspect).
    Combine :
      - statut suspect déclaré
      - betweenness élevé (coordinateur)
      - clustering élevé (réseau fermé)
      - voisins suspects
    """
    score = 0.0

    if G.nodes[node].get("suspect", False):
        score += 0.4

    # Betweenness normalisé
    score += bc.get(node, 0.0) * 0.3

    # Clustering élevé dans un contexte suspect
    suspect_neighbors = sum(1 for n in G.neighbors(node)
                            if G.nodes[n].get("suspect", False))
    total_neighbors = G.degree(node)
    if total_neighbors > 0:
        ratio_suspects = suspect_neighbors / total_neighbors
        score += ratio_suspects * 0.3

    return float(np.clip(score, 0.0, 1.0))


def full_report(G: nx.Graph) -> None:
    """Affiche un rapport complet de toutes les métriques."""
    print("\n" + "="*60)
    print("  MÉTRIQUES DU GRAPHE SOCIAL")
    print("="*60)

    print(f"\n📊 Structure globale")
    print(f"   Noeuds   : {G.number_of_nodes()}")
    print(f"   Arêtes   : {G.number_of_edges()}")
    print(f"   Densité  : {graph_density(G):.4f}")
    print(f"   Connexe  : {'Oui' if nx.is_connected(G) else 'Non'}")

    dc  = degree_centrality(G)
    bc  = betweenness_centrality(G)
    clc = closeness_centrality(G)
    pr  = pagerank(G)
    cc  = clustering_coefficients(G)

    print(f"\n{'Noeud':<8} {'Degré':>8} {'Betweenn':>10} "
          f"{'Closeness':>10} {'PageRank':>10} {'Cluster':>8} "
          f"{'Fraude':>8} {'Statut'}")
    print("-" * 72)

    for node in sorted(G.nodes()):
        risk = fraud_risk_score(G, node, bc, cc)
        ts   = trust_score(G, node)
        status = "⛔ SUSPECT" if G.nodes[node].get("suspect") else "✅ normal"
        print(f"{node:<8} {dc[node]:>8.3f} {bc[node]:>10.3f} "
              f"{clc[node]:>10.3f} {pr[node]:>10.3f} {cc[node]:>8.3f} "
              f"{risk:>8.3f}  {status}")

    print(f"\n🎯 Top 3 — Betweenness (coordinateurs)")
    for n, v in sorted(bc.items(), key=lambda x: -x[1])[:3]:
        print(f"   {n} : {v:.4f}")

    print(f"\n🎯 Top 3 — PageRank (influenceurs)")
    for n, v in sorted(pr.items(), key=lambda x: -x[1])[:3]:
        print(f"   {n} : {v:.4f}")

    print(f"\n⚠  Risque de fraude élevé (score > 0.5)")
    risks = {n: fraud_risk_score(G, n, bc, cc) for n in G.nodes()}
    for n, v in sorted(risks.items(), key=lambda x: -x[1]):
        if v > 0.5:
            print(f"   {n} : {v:.3f}")

    print("="*60)


if __name__ == "__main__":
    from main_analysis import build_social_graph
    G = build_social_graph()
    full_report(G)
