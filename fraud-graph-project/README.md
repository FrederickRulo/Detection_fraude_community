# 🕸️ Fraud Detection & Community Analysis with Graph Theory + Neo4j

> Détection de fraude et analyse de communautés basées sur la théorie des graphes et Neo4j.

---

## 📌 Description

Ce projet modélise un réseau social sous forme de graphe **G = (V, E)** pour :
- Détecter des comportements frauduleux (fraude bancaire, cybercriminalité, blanchiment...)
- Identifier des communautés suspectes (dealers, fournisseurs, faux comptes...)
- Mesurer la **confiance entre individus** avant toute collaboration

### Hypothèses du graphe
- Graphe **connexe**, **non orienté**, **sans boucle**
- Non valué au départ → les poids représentent le degré de confiance ou la fréquence des interactions
- Chaque sommet = un individu (U1, U2, ...)
- Chaque arête = un lien social / interaction

---

## 🏗️ Structure du dépôt

```
fraud-graph-project/
├── bash/           # Scripts d'automatisation (installation Neo4j, import/export)
├── c/              # Structures de graphes et algorithmes (DFS, BFS, cycles...)
├── python/         # Analyse avancée, visualisation, métriques, driver Neo4j
├── neo4j/          # Requêtes Cypher, schémas, procédures GDS
├── docs/           # Rapport, explications théoriques
└── latex/          # Présentation Beamer LaTeX
```

---

## 🚀 Démarrage rapide

### 1. Installer Neo4j automatiquement
```bash
cd bash
chmod +x install_neo4j.sh
sudo ./install_neo4j.sh
```

### 2. Importer les données
```bash
chmod +x import_data.sh
./import_data.sh
```

### 3. Lancer l'analyse Python
```bash
cd python
pip install -r requirements.txt
python main_analysis.py
```

### 4. Compiler et tester les algos C
```bash
cd c
make all
./fraud_graph
```

---

## 🔬 Algorithmes implémentés

| Algorithme | Langage | Fichier |
|------------|---------|---------|
| DFS (parcours profondeur) | C | `c/dfs.c` |
| BFS (parcours largeur) | C | `c/bfs.c` |
| Détection de cycles | C | `c/cycle_detection.c` |
| Détection de cliques | C | `c/clique.c` |
| Détection de communautés (Louvain) | Python | `python/community_detection.py` |
| Centralité (betweenness, degree) | Python | `python/metrics.py` |
| Visualisation du graphe | Python | `python/visualization.py` |
| Requêtes Neo4j (communautés, fraude) | Cypher | `neo4j/queries.cypher` |

---

## 🧠 Question centrale

> **"Comment peut-on mesurer la confiance entre plusieurs personnes avant de collaborer avec elles ?"**

**Réponse** : via l'analyse des sous-communautés G = G' ∪ G'' ∪ G''' ∪ ..., les métriques de centralité, et la détection de cliques/motifs suspects.

---

## 🛠️ Technologies

- **Neo4j** (base de données graphe + GDS Library)
- **Python** (networkx, py2neo, matplotlib, pandas)
- **C** (structures de données, algorithmes bas niveau)
- **Bash/Shell** (automatisation)
- **LaTeX/Beamer** (présentation)

---

## 📄 Licence

MIT — Projet académique.
