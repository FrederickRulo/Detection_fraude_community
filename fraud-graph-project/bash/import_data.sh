#!/bin/bash
# =============================================================================
# import_data.sh — Import/Export des données du graphe social dans Neo4j
# =============================================================================

set -e

NEO4J_URL="bolt://localhost:7687"
NEO4J_USER="neo4j"
NEO4J_PASS="${NEO4J_PASSWORD:-fraudgraph2024}"
DATA_DIR="$(dirname "$0")/../neo4j/data"
CYPHER_DIR="$(dirname "$0")/../neo4j"

GREEN='\033[0;32m'; YELLOW='\033[1;33m'; RED='\033[0;31m'; NC='\033[0m'
log() { echo -e "${GREEN}[✔]${NC} $1"; }
warn() { echo -e "${YELLOW}[⚠]${NC} $1"; }
error() { echo -e "${RED}[✘]${NC} $1"; exit 1; }

# Vérifie si cypher-shell est disponible
check_cypher_shell() {
    if ! command -v cypher-shell &>/dev/null; then
        error "cypher-shell introuvable. Neo4j est-il installé ?"
    fi
}

# Exécute un fichier Cypher
run_cypher() {
    local file="$1"
    local desc="$2"
    echo "  → $desc"
    cypher-shell -a "$NEO4J_URL" -u "$NEO4J_USER" -p "$NEO4J_PASS" \
        --file "$file" 2>/dev/null || warn "Erreur lors de l'exécution de $file"
}

# Exécute une requête Cypher inline
run_query() {
    cypher-shell -a "$NEO4J_URL" -u "$NEO4J_USER" -p "$NEO4J_PASS" \
        --cypher "$1" 2>/dev/null
}

import_graph() {
    echo ""
    echo "=============================="
    echo "  Import du graphe social"
    echo "=============================="

    check_cypher_shell

    # Nettoyage de la base
    warn "Suppression des données existantes..."
    run_query "MATCH (n) DETACH DELETE n"
    log "Base nettoyée."

    # Import des noeuds (individus)
    log "Import des individus (noeuds)..."
    run_cypher "$CYPHER_DIR/create_nodes.cypher" "Création des individus"

    # Import des relations (arêtes)
    log "Import des relations (arêtes)..."
    run_cypher "$CYPHER_DIR/create_edges.cypher" "Création des liens sociaux"

    # Application des labels de communauté
    log "Application des labels de communauté..."
    run_cypher "$CYPHER_DIR/apply_labels.cypher" "Labels communautaires"

    log "✅ Import terminé !"
    echo ""
    run_query "MATCH (n) RETURN count(n) AS total_noeuds"
    run_query "MATCH ()-[r]-() RETURN count(r)/2 AS total_aretes"
}

export_graph() {
    echo ""
    echo "=============================="
    echo "  Export du graphe"
    echo "=============================="

    mkdir -p "$DATA_DIR/export"
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    EXPORT_FILE="$DATA_DIR/export/graph_export_$TIMESTAMP.json"

    check_cypher_shell

    log "Export des noeuds en JSON..."
    run_query "MATCH (n) RETURN n" > "$DATA_DIR/export/nodes_$TIMESTAMP.csv"

    log "Export des relations en JSON..."
    run_query "MATCH (a)-[r]->(b) RETURN a.id, type(r), b.id, r.weight" \
        > "$DATA_DIR/export/edges_$TIMESTAMP.csv"

    log "✅ Export sauvegardé dans $DATA_DIR/export/"
}

run_tests() {
    echo ""
    echo "=============================="
    echo "  Tests du graphe"
    echo "=============================="

    check_cypher_shell

    echo "  [1/5] Connexité du graphe..."
    run_query "CALL gds.wcc.stats('socialGraph') YIELD componentCount
               RETURN componentCount AS nb_composantes" 2>/dev/null || \
        warn "GDS non disponible — test ignoré."

    echo "  [2/5] Détection de communautés..."
    run_cypher "$CYPHER_DIR/community_detection.cypher" "Louvain"

    echo "  [3/5] Recherche de cliques..."
    run_cypher "$CYPHER_DIR/clique_detection.cypher" "Détection de cliques"

    echo "  [4/5] Calcul de centralité..."
    run_query "CALL gds.pageRank.stats('socialGraph') YIELD ranIterations
               RETURN ranIterations" 2>/dev/null || warn "GDS non disponible."

    echo "  [5/5] Compter les noeuds suspects..."
    run_query "MATCH (n) WHERE n.suspect = true RETURN count(n) AS suspects"

    log "✅ Tests terminés."
}

# Menu principal
echo "=============================================="
echo "  Fraud Graph — Gestion des données Neo4j"
echo "=============================================="
echo ""
echo "  1) Importer le graphe"
echo "  2) Exporter le graphe"
echo "  3) Lancer les tests"
echo "  4) Tout faire (import + tests)"
echo ""
read -rp "Choix [1-4] : " choice

case $choice in
    1) import_graph ;;
    2) export_graph ;;
    3) run_tests ;;
    4) import_graph && run_tests ;;
    *) error "Choix invalide." ;;
esac
