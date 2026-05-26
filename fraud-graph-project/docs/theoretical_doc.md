# Documentation Théorique — Fraud Graph Project

## 1. Définitions mathématiques

### Graphe social G = (V, E, w)

Un **graphe social** est un triplet où :
- **V** = ensemble fini de sommets (individus U1, U2, ..., Un)
- **E ⊆ V × V** = ensemble d'arêtes (liens sociaux ou interactions)
- **w : E → [0, 1]** = fonction de pondération (confiance / fréquence)

**Propriétés structurelles du graphe :**
- **Connexe** : ∀ u, v ∈ V, il existe un chemin de u à v
- **Non orienté** : (u, v) ∈ E ⟺ (v, u) ∈ E
- **Sans boucle** : ∀ u ∈ V, (u, u) ∉ E
- **Densité** : δ(G) = 2|E| / (|V| × (|V| - 1))

---

## 2. Structures analysées

### Cycles
Un **cycle** dans G est une suite de sommets v₁, v₂, ..., vₖ, v₁ telle que chaque paire consécutive est reliée par une arête.

- Un cycle de longueur 3 (triangle) entre 3 suspects = **alerte maximale**
- Détection : DFS avec suivi du parent

### Cliques
Une **clique** K ⊆ V est un sous-ensemble de sommets tous reliés entre eux :
∀ u, v ∈ K, (u, v) ∈ E

- **Clique maximale** : impossible d'ajouter un sommet supplémentaire
- **Graphe complet Kₙ** : toutes les paires sont reliées → densité = 1
- Algorithme utilisé : **Bron–Kerbosch** (complexité O(3^(n/3)))

### Sous-communautés
Partition du graphe : G = G' ∪ G'' ∪ G''' ∪ ...

Chaque sous-graphe G^(k) représente une communauté avec :
- Forte densité interne
- Faible densité externe
- Modularité Q = Σ [Aᵢⱼ - kᵢkⱼ/2m] δ(cᵢ, cⱼ)

---

## 3. Métriques de centralité

### Degré de centralité
$$C_D(v) = \frac{\deg(v)}{|V| - 1}$$
→ mesure le nombre direct de connexions

### Betweenness Centrality
$$C_B(v) = \sum_{s \neq v \neq t} \frac{\sigma_{st}(v)}{\sigma_{st}}$$
→ mesure l'importance comme intermédiaire (pont entre communautés)

### Closeness Centrality
$$C_C(v) = \frac{|V| - 1}{\sum_{u \neq v} d(u, v)}$$
→ mesure la proximité au reste du réseau

### PageRank
$$PR(v) = \frac{1 - d}{|V|} + d \sum_{u \in N(v)} \frac{PR(u)}{\deg(u)}$$
→ mesure l'influence dans le réseau (damping factor d ≈ 0.85)

---

## 4. Mesure de confiance

### Modèle adopté

La **confiance** entre deux individus u et v est modélisée par :

1. **Confiance directe** : w(u, v) si (u, v) ∈ E
2. **Confiance indirecte** : 1 - d_w(u, v) où d_w est la distance pondérée
3. **Score de communauté** : bonus si u et v appartiennent à la même communauté légitime

### Algorithme de décision

Avant une collaboration entre u et v :
1. Calculer confiance(u, v) avec Dijkstra pondéré
2. Vérifier les communautés d'appartenance
3. Analyser le coefficient de clustering des voisins communs
4. Alerter si un suspect est à ≤ 2 sauts
5. Score final : **VERT** (≥ 0.7), **ORANGE** (0.4–0.7), **ROUGE** (< 0.4)

---

## 5. Algorithmes

### DFS — Parcours en profondeur
- Complexité : O(V + E)
- Utilisations : connexité, détection de cycles, composantes connexes

### BFS — Parcours en largeur
- Complexité : O(V + E)
- Utilisations : plus court chemin (non pondéré), distances, niveaux

### Bron–Kerbosch (cliques)
- Complexité : O(3^(n/3))
- Retourne toutes les cliques maximales
- Motifs suspects : cliques de taille ≥ 3 avec ≥ 2 membres suspects

### Louvain (communautés)
- Maximisation de la modularité Q
- Complexité : O(n log n)
- Retourne une partition hiérarchique du graphe

---

## 6. Structure du dépôt GitHub

```
fraud-graph-project/
├── bash/
│   ├── install_neo4j.sh      # Installation automatique Neo4j
│   └── import_data.sh        # Import/Export/Tests
├── c/
│   ├── graph.h               # Structures de données
│   ├── graph.c               # Implémentation du graphe
│   ├── algorithms.c          # DFS, BFS, cycles, cliques
│   ├── main.c                # Programme principal
│   └── Makefile
├── python/
│   ├── main_analysis.py      # Analyse principale
│   ├── neo4j_driver.py       # Driver Neo4j
│   └── requirements.txt
├── neo4j/
│   └── queries.cypher        # Requêtes Cypher + GDS
├── docs/
│   └── theoretical_doc.md    # Ce document
└── latex/
    └── presentation.tex      # Beamer LaTeX
```

---

## 7. Références

- Bondy, J.A., Murty, U.S.R. — *Graph Theory with Applications*
- Blondel et al. (2008) — *Fast unfolding of communities in large networks* (Louvain)
- Bron, C., Kerbosch, J. (1973) — *Finding all cliques of an undirected graph*
- Neo4j Graph Data Science Library Documentation
