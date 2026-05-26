"""
community_detection.py — Détection et analyse des sous-communautés du graphe
Projet : Détection de fraude et analyse de communautés

G = G' ∪ G'' ∪ G''' ∪ ...
Chaque sous-graphe représente une communauté spécifique.
"""

import networkx as nx
import numpy as np
from collections import defaultdict
from typing import Dict, List, Tuple


# ─── Algorithme de Louvain (greedy modularity) ────────────────────────────────

def louvain_communities(G: nx.Graph) -> Tuple[Dict[str, int], List[set]]:
    """
    Détecte les communautés via maximisation de la modularité (Louvain).
    Retourne :
      - community_map : {noeud: id_communauté}
      - communities   : liste de sets de noeuds
    """
    from networkx.algorithms.community import greedy_modularity_communities
    communities = list(greedy_modularity_communities(G, weight="weight"))
    community_map = {}
    for idx, comm in enumerate(communities):
        for node in comm:
            community_map[node] = idx
    return community_map, communities


# ─── Analyse d'une communauté ─────────────────────────────────────────────────

def analyze_community(G: nx.Graph, members: set) -> Dict:
    """
    Analyse détaillée d'une communauté :
    densité interne, ratio suspects, type probable.
    """
    subgraph = G.subgraph(members)
    n = len(members)
    suspects = [m for m in members if G.nodes[m].get("suspect", False)]
    suspect_ratio = len(suspects) / n if n > 0 else 0

    # Densité interne
    density = nx.density(subgraph)

    # Poids moyen des arêtes internes
    weights = [d.get("weight", 0.5) for _, _, d in subgraph.edges(data=True)]
    avg_weight = float(np.mean(weights)) if weights else 0.0

    # Coefficient de clustering moyen
    avg_clustering = nx.average_clustering(subgraph, weight="weight") if n > 1 else 0.0

    # Type estimé de communauté
    declared_types = [G.nodes[m].get("community", "unknown") for m in members]
    most_common = max(set(declared_types), key=declared_types.count)

    # Niveau de risque
    if suspect_ratio >= 0.6 and density >= 0.5:
        risk_level = "CRITIQUE"
    elif suspect_ratio >= 0.3 or density >= 0.7:
        risk_level = "ÉLEVÉ"
    elif suspect_ratio > 0:
        risk_level = "MODÉRÉ"
    else:
        risk_level = "FAIBLE"

    return {
        "size"           : n,
        "members"        : sorted(members),
        "suspects"       : suspects,
        "suspect_ratio"  : suspect_ratio,
        "density"        : density,
        "avg_weight"     : avg_weight,
        "avg_clustering" : avg_clustering,
        "dominant_type"  : most_common,
        "risk_level"     : risk_level,
    }


# ─── Détection des ponts entre communautés ────────────────────────────────────

def find_bridges(G: nx.Graph) -> List[Tuple[str, str]]:
    """
    Trouve les ponts du graphe : arêtes dont la suppression
    déconnecte le graphe. Un pont = lien critique entre communautés.
    """
    return list(nx.bridges(G))


def find_articulation_points(G: nx.Graph) -> List[str]:
    """
    Points d'articulation : sommets dont la suppression
    déconnecte le graphe. Souvent = coordinateurs clés.
    """
    return list(nx.articulation_points(G))


# ─── Prédiction de comportement ───────────────────────────────────────────────

def predict_suspect_propagation(G: nx.Graph, community_map: Dict[str, int],
                                 steps: int = 2) -> Dict[str, float]:
    """
    Prédit la probabilité qu'un individu soit influencé par des suspects,
    en simulant une propagation sur `steps` sauts.

    Formule : influence(v) = Σ w(u,v) × suspect(u) × (1/dist)
    """
    influence = defaultdict(float)

    for node in G.nodes():
        if G.nodes[node].get("suspect", False):
            # BFS depuis ce suspect
            visited = {node: 0}
            queue = [node]
            while queue:
                cur = queue.pop(0)
                depth = visited[cur]
                if depth >= steps:
                    continue
                for nb in G.neighbors(cur):
                    if nb not in visited:
                        visited[nb] = depth + 1
                        w = G[cur][nb].get("weight", 0.5)
                        decay = 1.0 / (visited[nb] + 1)
                        influence[nb] += w * decay
                        queue.append(nb)

    # Normaliser
    if influence:
        max_inf = max(influence.values())
        if max_inf > 0:
            influence = {k: v / max_inf for k, v in influence.items()}

    return dict(influence)


# ─── Rapport complet ──────────────────────────────────────────────────────────

def community_report(G: nx.Graph) -> None:
    """Rapport détaillé des communautés détectées."""
    community_map, communities = louvain_communities(G)

    print("\n" + "="*60)
    print("  ANALYSE DES COMMUNAUTÉS")
    print("="*60)
    print(f"\n  {len(communities)} communauté(s) détectée(s)\n")

    for idx, members in enumerate(communities):
        info = analyze_community(G, members)
        risk_color = {
            "CRITIQUE": "\033[1;31m",
            "ÉLEVÉ":    "\033[0;31m",
            "MODÉRÉ":   "\033[0;33m",
            "FAIBLE":   "\033[0;32m",
        }.get(info["risk_level"], "")
        reset = "\033[0m"

        print(f"  Communauté {idx} ({info['dominant_type'].upper()}) "
              f"— {risk_color}Risque {info['risk_level']}{reset}")
        print(f"    Membres     : {info['members']}")
        print(f"    Suspects    : {info['suspects']} "
              f"({info['suspect_ratio']:.0%})")
        print(f"    Densité     : {info['density']:.3f}")
        print(f"    Poids moy.  : {info['avg_weight']:.3f}")
        print(f"    Clustering  : {info['avg_clustering']:.3f}")
        print()

    # Ponts et points d'articulation
    bridges = find_bridges(G)
    art_pts = find_articulation_points(G)

    print(f"  🌉 Ponts critiques ({len(bridges)}) :")
    for u, v in bridges:
        print(f"    {u} — {v}")

    print(f"\n  🔑 Points d'articulation ({len(art_pts)}) :")
    for p in art_pts:
        print(f"    {p} ({G.nodes[p].get('community', '?')})")

    # Propagation de l'influence suspecte
    influence = predict_suspect_propagation(G, community_map)
    print(f"\n  🔴 Influence suspecte sur individus normaux :")
    for node, score in sorted(influence.items(), key=lambda x: -x[1]):
        if not G.nodes[node].get("suspect", False) and score > 0.2:
            print(f"    {node} : {score:.3f}")

    print("="*60)


if __name__ == "__main__":
    from main_analysis import build_social_graph
    G = build_social_graph()
    community_report(G)
