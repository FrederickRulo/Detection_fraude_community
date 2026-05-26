#!/bin/bash
# =============================================================================
# run_tests.sh — Tests automatisés du graphe (C + Python + Neo4j)
# =============================================================================

set -e

GREEN='\033[0;32m'; RED='\033[0;31m'; YELLOW='\033[1;33m'; NC='\033[0m'
PASS=0; FAIL=0

pass() { echo -e "${GREEN}[PASS]${NC} $1"; ((PASS++)); }
fail() { echo -e "${RED}[FAIL]${NC} $1"; ((FAIL++)); }
section() { echo -e "\n${YELLOW}=== $1 ===${NC}"; }

# ─── Tests C ──────────────────────────────────────────────────────────────────
section "Tests C — Algorithmes de graphe"

C_DIR="$(dirname "$0")/../c"
cd "$C_DIR"

if make all > /dev/null 2>&1; then
    pass "Compilation C réussie"
else
    fail "Compilation C échouée"
fi

OUTPUT=$(./fraud_graph 2>&1)

echo "$OUTPUT" | grep -q "DFS visite" && pass "DFS fonctionne" || fail "DFS absent"
echo "$OUTPUT" | grep -q "BFS visite" && pass "BFS fonctionne" || fail "BFS absent"
echo "$OUTPUT" | grep -q "Cycle" && pass "Détection de cycles OK" || fail "Détection cycles absente"
echo "$OUTPUT" | grep -q "Clique" && pass "Détection de cliques OK" || fail "Détection cliques absente"
echo "$OUTPUT" | grep -q "SUSPECT" && pass "Rapport suspects OK" || fail "Rapport suspects absent"
echo "$OUTPUT" | grep -q "Connexe" && pass "Test connexité OK" || fail "Test connexité absent"

# ─── Tests Python ─────────────────────────────────────────────────────────────
section "Tests Python — Analyse avancée"

PY_DIR="$(dirname "$0")/../python"
cd "$PY_DIR"

python3 -c "import networkx" 2>/dev/null && pass "networkx installé" || fail "networkx manquant (pip install networkx)"
python3 -c "import matplotlib" 2>/dev/null && pass "matplotlib installé" || fail "matplotlib manquant"
python3 -c "import numpy" 2>/dev/null && pass "numpy installé" || fail "numpy manquant"

# Test analyse principale
if python3 -c "
from main_analysis import build_social_graph, compute_metrics, find_cliques
G = build_social_graph()
assert G.number_of_nodes() == 10, 'Nombre de noeuds incorrect'
assert G.number_of_edges() == 12, 'Nombre aretes incorrect'
m = compute_metrics(G)
assert m['is_connected'] == True, 'Graphe doit etre connexe'
cliques = find_cliques(G)
assert any(len(c) >= 3 for c in cliques), 'Aucune clique de taille 3'
print('OK')
" 2>/dev/null | grep -q "OK"; then
    pass "Graphe NetworkX : 10 noeuds, 12 arêtes, connexe, cliques trouvées"
else
    fail "Erreur dans main_analysis.py"
fi

# Test métriques
if python3 -c "
from main_analysis import build_social_graph, compute_metrics
G = build_social_graph()
m = compute_metrics(G)
assert 'betweenness_centrality' in m
assert 'trust_scores' in m
# U1 doit avoir betweenness élevé (pont entre communautés)
bc = m['betweenness_centrality']
top = max(bc, key=bc.get)
assert top == 'U1', f'Attendu U1 comme pont central, obtenu {top}'
print('OK')
" 2>/dev/null | grep -q "OK"; then
    pass "Métriques : betweenness, trust_scores, U1 pont central"
else
    fail "Erreur dans les métriques"
fi

# Test détection communautés
if python3 -c "
from main_analysis import build_social_graph, detect_communities
G = build_social_graph()
cmap, comms = detect_communities(G)
assert len(comms) >= 2, 'Doit détecter au moins 2 communautés'
print('OK')
" 2>/dev/null | grep -q "OK"; then
    pass "Louvain : >= 2 communautés détectées"
else
    fail "Erreur détection communautés"
fi

# ─── Tests Neo4j (optionnel) ──────────────────────────────────────────────────
section "Tests Neo4j (optionnel — skip si non démarré)"

if command -v cypher-shell &>/dev/null; then
    NEO4J_PASS="${NEO4J_PASSWORD:-fraudgraph2024}"
    if cypher-shell -u neo4j -p "$NEO4J_PASS" \
        --cypher "RETURN 1 AS ok" > /dev/null 2>&1; then

        COUNT=$(cypher-shell -u neo4j -p "$NEO4J_PASS" \
            --cypher "MATCH (n) RETURN count(n) AS c" 2>/dev/null | grep -oP '\d+' | tail -1)
        [ "$COUNT" -gt 0 ] && pass "Neo4j : $COUNT noeuds présents" || fail "Neo4j : base vide"
    else
        echo -e "${YELLOW}[SKIP]${NC} Neo4j non joignable"
    fi
else
    echo -e "${YELLOW}[SKIP]${NC} cypher-shell non installé"
fi

# ─── Résumé ───────────────────────────────────────────────────────────────────
echo ""
echo "=============================="
echo "  RÉSULTATS : ${PASS} PASS  |  ${FAIL} FAIL"
echo "=============================="
[ "$FAIL" -eq 0 ] && echo -e "${GREEN}✅ Tous les tests passent !${NC}" \
                  || echo -e "${RED}⚠  $FAIL test(s) échoué(s).${NC}"
